"""Run a new project from the first step to a restored backup, with real Terraform and the real provider.

Stand-ins answer for the Cloudflare API and for R2, so it needs no account and changes nothing.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
from fakes import ACCOUNT, KEY_ID, SECRET, Cloudflare, Storage, hide_colours, serve

ROOT = Path(__file__).resolve().parents[1]
STACK = "accounts/main/kv"
KV = """
resource "cloudflare_workers_kv_namespace" "this" {
  for_each   = toset(["one", "two"])
  account_id = "%s"
  title      = each.key
}
"""
pytestmark = pytest.mark.skipif(
    os.name == "nt" or not shutil.which("terraform"), reason="needs Terraform and a Unix terminal"
)


class Project:
    def __init__(self, folder: Path, env: dict[str, str]) -> None:
        self.folder, self.env = folder, env

    def tool(self, *words: str, code: int = 0) -> str:
        done = subprocess.run(
            [sys.executable, *words], cwd=self.folder, env=self.env, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", check=False,
        )  # fmt: skip
        assert done.returncode == code, done.stdout
        return done.stdout

    def answer(self, reply: str, *words: str, code: int = 0) -> str:
        """Run a command in a terminal, and type a reply when it asks."""
        terminal, theirs = os.openpty()
        run = subprocess.Popen(
            [sys.executable, *words], cwd=self.folder, env=self.env, stdin=theirs, stdout=theirs, stderr=theirs
        )
        os.close(theirs)
        shown = b""
        while True:
            try:
                data = os.read(terminal, 65536)
            except OSError:  # The other end closed.
                break
            shown += data
            if shown.endswith(b"Type yes: "):
                os.write(terminal, f"{reply}\n".encode())
            if not data:
                break
        os.close(terminal)
        text = hide_colours(shown.decode())
        assert run.wait() == code, text
        return text

    def edit(self, name: str, old: str, new: str) -> None:
        path = self.folder / name
        text = path.read_text()
        assert old in text
        path.write_text(text.replace(old, new))

    def git(self, *words: str) -> None:
        who = ["-c", "user.name=test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false"]
        subprocess.run(["git", *who, *words], cwd=self.folder, check=True, capture_output=True)


@pytest.fixture
def things() -> dict[str, dict[str, object]]:
    return {}


@pytest.fixture
def objects() -> dict[str, bytes]:
    return {}


@pytest.fixture
def project(tmp_path: Path, things: dict[str, object], objects: dict[str, bytes]) -> Iterator[Project]:
    folder = tmp_path / "project"
    subprocess.run([sys.executable, ROOT / "new-project.py", folder], check=True, capture_output=True)
    shutil.rmtree(folder / "accounts/main/website")
    with serve(Cloudflare, things=things) as api, serve(Storage, objects=objects) as storage:
        env = {k: v for k, v in os.environ.items() if not k.startswith(("AWS_", "CLOUDFLARE_", "TF_VAR_", "TF_CLI"))}
        env |= {"CLOUDFLARE_BASE_URL": api, "CLOUDFLARE_API_TOKEN": "0" * 40, "PYTHONDONTWRITEBYTECODE": "1"}
        made = Project(folder, env)
        made.edit("accounts/main/state/terraform.tfvars", "0" * 32, ACCOUNT)
        # R2's own address needs the internet, so point the module's output at the stand-in.
        made.edit(
            "modules/state-buckets/outputs.tf",
            "https://${local.host}",
            f'${{replace(local.host, "/.*/", "{storage}")}}',
        )
        yield made


def test_from_an_empty_account_to_a_restored_backup(
    project: Project, things: dict[str, object], objects: dict[str, bytes]
) -> None:
    first = ("tools/first_run.py", "accounts/main")
    assert "nothing was created" in project.answer("no", *first, code=1)
    assert not things
    assert "export AWS_ACCESS_KEY_ID" in project.answer("yes", *first)
    assert "/r2/buckets/example-terraform-state-backup/lock" in things

    # A wrong key changes nothing, and the next try carries on.
    project.env.update(AWS_ACCESS_KEY_ID="wrong", AWS_SECRET_ACCESS_KEY=SECRET)
    project.tool(*first, code=1)
    assert (project.folder / "accounts/main/state/terraform.tfstate").exists()
    project.env.update(AWS_ACCESS_KEY_ID=KEY_ID)
    assert "a new plan shows no changes" in project.tool(*first)
    assert list(objects) == ["example-terraform-state/accounts/main/state/terraform.tfstate"]
    assert not list((project.folder / "accounts/main/state").glob("*.tfstate*"))
    assert "already set up" in project.tool(*first)

    # Add a stack, and approve its plan by fingerprint, as the pipelines do.
    stack = project.folder / STACK
    shutil.copytree(project.folder / "accounts/main/state", stack, ignore=shutil.ignore_patterns(".terraform", "tests"))
    for name in ("buckets.tf", "outputs.tf", "variables.tf", "terraform.tfvars"):
        (stack / name).unlink()
    project.edit(f"{STACK}/backend.tf", "main/state/", "main/kv/")
    (stack / "kv.tf").write_text(KV % ACCOUNT)
    project.git("init", "-q", "-b", "main")
    project.git("add", "-A")
    project.git("commit", "-qm", "start")
    plan = ("tools/stack.py", "plan", STACK, "--fingerprints", "approved.json")
    apply = ("tools/stack.py", "apply", STACK, "--approved", "approved.json", "--record", "records")
    assert "2 to add" in project.tool(*plan)

    assert "nobody is here to approve" in project.tool("tools/stack.py", "apply", STACK, code=1)
    project.edit(f"{STACK}/kv.tf", '"two"', '"two", "three"')
    assert "isn't the plan that was approved" in project.tool(*apply, code=1)
    assert not [name for name in things if "/kv/" in name]
    project.edit(f"{STACK}/kv.tf", '"two", "three"', '"two"')
    assert "a new plan shows no changes" in project.tool(*apply)
    record = json.loads((project.folder / "records/accounts_main_kv.json").read_text())
    assert (record["outcome"], record["counts"]["add"], len(record["commit"])) == ("applied", 2, 40)
    assert not list(project.folder.rglob("*.tfplan"))

    # The checks need no credentials, even though Terraform now remembers a backend that does. A plan still works after.
    keys = {name: project.env.pop(name) for name in list(project.env) if name.startswith(("AWS_", "CLOUDFLARE_"))}
    assert f"ok     {STACK}" in project.tool("tools/stack.py", "check")
    project.env.update(keys)

    # Someone changes it in the dashboard.
    assert "0 drifted" in project.tool("tools/stack.py", "drift")
    one = next(v for v in things.values() if isinstance(v, dict) and v.get("title") == "one")
    one["title"] = "changed by hand"
    assert "1 drifted" in project.tool("tools/stack.py", "drift", code=2)
    assert "a new plan shows no changes" in project.answer("yes", "tools/stack.py", "apply", STACK)
    assert {v["title"] for k, v in things.items() if "/kv/" in k} == {"one", "two"}

    # A deletion needs a reason, and a held lock stops an apply.
    project.edit(f"{STACK}/kv.tf", '"one", "two"', '"one"')
    assert "Stopped: not approved" in project.tool(*plan, code=1)
    assert json.loads((project.folder / "approved.json").read_text()) == {}
    (stack / "approvals.txt").write_text('remove cloudflare_workers_kv_namespace.this["two"]  # CHG1: retired\n')
    project.tool(*plan)
    key = f"example-terraform-state/{STACK}/terraform.tfstate"
    objects[f"{key}.tflock"] = b'{"ID": "1", "Who": "someone else"}'
    assert "someone else" in project.tool(*apply, code=1)
    del objects[f"{key}.tflock"]
    project.tool(*apply)
    assert {v["title"] for k, v in things.items() if "/kv/" in k} == {"one"}

    # Lose the state, and put it back.
    project.tool("tools/state_backup.py", "backup", "accounts/main")
    del objects[key]
    (stack / "approvals.txt").unlink()
    assert "1 to add" in project.tool("tools/stack.py", "plan", STACK)
    newest = project.tool("tools/state_backup.py", "list", "accounts/main", "--stack", STACK).split()[0]
    project.tool("tools/state_backup.py", "restore", "accounts/main", "--backup", newest)
    assert "No changes" in project.tool("tools/stack.py", "plan", STACK)


def test_an_apply_that_fails_leaves_a_record_and_no_plan(project: Project, things: dict[str, object]) -> None:
    project.env.update(AWS_ACCESS_KEY_ID=KEY_ID, AWS_SECRET_ACCESS_KEY=SECRET)
    project.answer("yes", "tools/first_run.py", "accounts/main")
    stack = project.folder / "accounts/main/state"
    (stack / "kv.tf").write_text(KV.replace('"one", "two"', '"one", "refused"') % ACCOUNT)
    name = "accounts/main/state"
    project.tool("tools/stack.py", "plan", name, "--fingerprints", "approved.json")
    words = ("apply", name, "--approved", "approved.json", "--record", "records")
    assert "terraform apply failed" in project.tool("tools/stack.py", *words, code=1)
    record = json.loads((project.folder / "records/accounts_main_state.json").read_text())
    assert record["outcome"] == "failed"
    assert not list(project.folder.rglob("*.tfplan"))

    # Terraform remembers the part that worked, so the next plan has only the rest.
    assert "1 to add" in project.tool("tools/stack.py", "plan", name)


def test_brings_existing_objects_into_a_stack(project: Project, things: dict[str, dict[str, object]]) -> None:
    for title, key in (("sessions", "a" * 32), ("prices", "b" * 32)):
        things[f"/storage/kv/namespaces/{key}"] = {"id": key, "title": title, "supports_url_encoding": True}
    before = json.dumps(things, sort_keys=True)

    only = "--only=workers_kv_namespace"
    project.tool("discover/discover.py", "find", "--account-id", ACCOUNT, "--account-only", only)
    text = project.tool("discover/discover.py", "generate", "discovered/account")
    assert "2 to import, 0 that would change something" in text

    assert f"Next: python3 tools/stack.py new accounts/main/account --from {Path('discovered/account')}" in text
    text = project.tool("tools/stack.py", "new", STACK, "--from", "discovered/account")
    assert f"Next: python3 tools/stack.py plan {STACK}" in text
    made = project.folder / STACK
    assert f'key = "{STACK}/terraform.tfstate"' in (made / "backend.tf").read_text()
    assert (made / ".terraform.lock.hcl").read_text() == (
        project.folder / "accounts/main/state/.terraform.lock.hcl"
    ).read_text()
    assert not (made / "REPORT.md").exists()
    # The rest needs no bucket, so keep this stack's state on the machine.
    (made / "backend.tf").write_text('terraform {\n  backend "local" {}\n}\n')
    (project.folder / "accounts/main/backend.hcl").write_text("")
    shutil.rmtree(project.folder / "accounts/main/state")
    project.git("init", "-q")
    project.git("add", "-A")
    project.git("commit", "-qm", "first")
    text = project.answer("yes", "tools/stack.py", "apply", STACK)
    assert "a new plan shows no changes" in text
    assert json.dumps(things, sort_keys=True) == before
    assert "0 drifted" in project.tool("tools/stack.py", "drift", STACK)
