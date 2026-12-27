from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import plan_check
import pytest
import stack
from stack import StackError


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    files = {
        "accounts/one/backend.hcl": "",
        "accounts/one/web/backend.tf": 'terraform {\n  backend "s3" {\n    key = "one/web"\n  }\n}\n',
        "accounts/one/web/main.tf": 'module "zone" {\n  source = "../../../modules/zone"\n}\n',
        "accounts/one/dns/backend.tf": 'terraform {\n  backend "s3" {\n    key = "one/dns"\n  }\n}\n',
        "accounts/two/web/backend.tf": "terraform {\n  cloud {\n  }\n}\n",
        "modules/zone/main.tf": 'module "deep" {\n  source = "../deep"\n}\n',
        "modules/deep/main.tf": "",
        "README.md": "",
    }
    for name, text in files.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text)
    monkeypatch.setattr(stack, "ROOT", tmp_path)
    monkeypatch.chdir(tmp_path)
    git("init", "-q", "-b", "main")
    commit()
    return tmp_path


def git(*words: str) -> None:
    who = ["-c", "user.name=test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false"]
    subprocess.run(["git", *who, *words], check=True, capture_output=True)


def commit() -> None:
    git("add", "-A")
    git("commit", "-qm", "change")


def changed(capsys: pytest.CaptureFixture[str], *more: str) -> list[str]:
    commit()
    assert stack.main(["list", "--changed-since", "HEAD~1", *more]) == 0
    return capsys.readouterr().out.split()


def test_a_change_picks_only_its_own_stack(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (project / "accounts/one/dns/records.tf").write_text("")
    assert changed(capsys) == ["accounts/one/dns"]


def test_a_module_change_picks_every_stack_that_uses_it(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (project / "modules/deep/main.tf").write_text("# changed\n")
    assert changed(capsys) == ["accounts/one/web"]


def test_new_backend_settings_pick_the_whole_account(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (project / "accounts/one/backend.hcl").write_text("# changed\n")
    assert changed(capsys) == ["accounts/one/dns", "accounts/one/web"]


def test_a_document_picks_nothing(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (project / "README.md").write_text("changed\n")
    assert changed(capsys) == []


def test_no_earlier_run_means_everything(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    for base in ("", "0" * 40):
        assert stack.main(["list", "--changed-since", base, "--only", "accounts/one"]) == 0
        assert capsys.readouterr().out.split() == ["accounts/one/dns", "accounts/one/web"]


def test_a_deleted_stack_needs_a_reason(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    for name in ("backend.tf",):
        (project / "accounts/one/dns" / name).unlink()
    commit()
    assert stack.main(["list", "--changed-since", "HEAD~1"]) == 1
    assert "forget accounts/one/dns  # <reason>" in capsys.readouterr().err
    assert stack.main(["list", "--changed-since", "HEAD~1", "--only", "accounts/two"]) == 0
    (project / "approvals.txt").write_text("forget accounts/one/dns  # CHG1: its records were removed last week\n")
    assert stack.main(["list", "--changed-since", "HEAD~1"]) == 0


def test_a_stack_can_move_if_its_state_stays_put(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (project / "accounts/one/dns").rename(project / "accounts/one/records")
    assert changed(capsys) == ["accounts/one/records"]


def test_refuses_a_folder_that_is_not_a_stack(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert stack.main(["plan", "modules/zone"]) == 1
    assert "not a stack" in capsys.readouterr().err
    assert stack.main(["list", "--only", "accounts/three"]) == 1


def test_r2_state_needs_a_backend_file(project: Path) -> None:
    (project / "accounts/one/backend.hcl").unlink()
    with pytest.raises(StackError, match=r"no backend\.hcl"):
        stack.init(project / "accounts/one/web")


def put_account(project: Path, stack_name: str, account_id: str) -> None:
    (project / stack_name / "terraform.tfvars").write_text(f'account_id = "{account_id}"\n')


def test_refuses_two_stacks_with_one_state(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (project / "accounts/one/dns/backend.tf").write_text((project / "accounts/one/web/backend.tf").read_text())
    for command in (["list"], ["plan"], ["apply", "accounts/one/dns"], ["drift"], ["check"]):
        assert stack.main(command) == 1
        assert "accounts/one/dns and accounts/one/web both keep their state in one/web" in capsys.readouterr().err


def test_refuses_one_account_id_in_two_accounts(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    put_account(project, "accounts/one/web", "a" * 32)
    put_account(project, "accounts/two/web", "a" * 32)
    assert stack.main(["plan"]) == 1
    assert "accounts/one and accounts/two have the same account_id" in capsys.readouterr().err


def test_refuses_two_account_ids_in_one_account(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    put_account(project, "accounts/one/web", "a" * 32)
    put_account(project, "accounts/one/dns", "b" * 32)
    assert stack.main(["plan"]) == 1
    assert "accounts/one has more than one account_id" in capsys.readouterr().err


def test_ignores_account_ids_nobody_filled_in(project: Path) -> None:
    put_account(project, "accounts/one/web", "0" * 32)
    put_account(project, "accounts/two/web", "0" * 32)
    assert stack.main(["list"]) == 0


S3 = 'terraform {\n  backend "s3" {\n    key = "%s/terraform.tfstate"\n  }\n}\n'
HCP = 'terraform {\n  cloud {\n    workspaces {\n      name    = "%s"\n      project = "%s"\n    }\n  }\n}\n'


def test_a_new_stack_copies_another_and_gets_its_own_state(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    web = project / "accounts/one/web"
    (web / "backend.tf").write_text(S3 % "accounts/one/web")
    for name in (
        "terraform.tfvars",
        "approvals.txt",
        "terraform.tfstate",
        ".terraform/stack.tfplan",
        "tests/a.tftest.hcl",
    ):
        (web / name).parent.mkdir(exist_ok=True)
        (web / name).write_text("old")
    assert stack.main(["new", "accounts/one/shop", "--from", "accounts/one/web"]) == 0
    shop = project / "accounts/one/shop"
    assert (shop / "backend.tf").read_text() == S3 % "accounts/one/shop"
    # Its state, its plans and the reasons for its removals stay behind.
    assert sorted(p.name for p in shop.iterdir()) == ["backend.tf", "main.tf", "terraform.tfvars", "tests"]
    assert "python3 tools/stack.py plan accounts/one/shop" in capsys.readouterr().out
    assert stack.main(["new", "accounts/two/shop", "--from", "accounts/one/shop"]) == 0
    assert (project / "accounts/two/shop/backend.tf").read_text() == S3 % "accounts/two/shop"
    assert stack.main(["list"]) == 0


def test_a_new_stack_from_a_discovery_uses_the_settings_of_its_account(project: Path) -> None:
    found = project / "discovered/zones/example.com"
    found.mkdir(parents=True)
    for name in (
        "dns_record.tf",
        "imports.tf",
        "terraform.tfvars",
        "REPORT.md",
        ".discover.json",
        ".terraform.lock.hcl",
    ):
        (found / name).write_text("one system")
    (project / "accounts/one/web/backend.tf").write_text(S3 % "accounts/one/web")
    (project / "accounts/one/web/.terraform.lock.hcl").write_text("every system")
    assert stack.main(["new", "accounts/one/zones/example.com", "--from", "discovered/zones/example.com"]) == 0
    made = project / "accounts/one/zones/example.com"
    assert (made / "backend.tf").read_text() == S3 % "accounts/one/zones/example.com"
    assert (made / ".terraform.lock.hcl").read_text() == "every system"
    assert sorted(p.name for p in made.glob("*.*") if p.suffix != ".hcl") == [
        "backend.tf", "dns_record.tf", "imports.tf", "terraform.tfvars",
    ]  # fmt: skip


def test_a_new_stack_from_an_example_is_ready_to_fill_in(
    project: Path, tmp_path_factory: pytest.TempPathFactory, capsys: pytest.CaptureFixture[str]
) -> None:
    # The examples are in a clone of the repository this project was made from, outside the project.
    example = tmp_path_factory.mktemp("clone") / "examples" / "waf"
    (example / "tests").mkdir(parents=True)
    for name in ("rules.tf", "README.md", "tests/plan.tftest.hcl"):
        (example / name).write_text("")
    (example / "terraform.tfvars.example").write_text('zone_id = "1"\n')
    (project / "accounts/one/web/backend.tf").write_text(S3 % "accounts/one/web")
    assert stack.main(["new", "accounts/one/waf", "--from", str(example)]) == 0
    made = project / "accounts/one/waf"
    assert (made / "backend.tf").read_text() == S3 % "accounts/one/waf"
    # Terraform and its tests read terraform.tfvars by themselves. They ignore the example file.
    assert (made / "terraform.tfvars").read_text() == 'zone_id = "1"\n'
    assert not (made / "terraform.tfvars.example").exists()
    assert (made / "tests/plan.tftest.hcl").exists()
    assert "Put your own values in accounts/one/waf/terraform.tfvars" in capsys.readouterr().out


def test_a_new_stack_in_hcp_terraform_gets_its_own_workspace(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (project / "accounts/two/web/backend.tf").write_text(HCP % ("cloudflare-two-web", "cloudflare-two"))
    assert stack.main(["new", "accounts/two/zones/example.com", "--from", "accounts/two/web"]) == 0
    made = (project / "accounts/two/zones/example.com/backend.tf").read_text()
    assert made == HCP % ("cloudflare-two-zones-example-com", "cloudflare-two")
    assert "hcp-terraform" in capsys.readouterr().out
    assert stack.main(["new", "accounts/three/web", "--from", "accounts/two/web"]) == 0
    assert (project / "accounts/three/web/backend.tf").read_text() == HCP % ("cloudflare-three-web", "cloudflare-three")


def test_a_new_stack_is_refused_when_it_would_not_be_safe(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (project / "accounts/one/web/backend.tf").write_text(S3 % "accounts/one/web")
    for folder, source, why in (
        ("accounts/one/web", "accounts/one/dns", "already there"),
        ("modules/shop", "accounts/one/web", "accounts/<account>/"),
        ("accounts/shop", "accounts/one/web", "accounts/<account>/"),
        ("accounts/one/shop", "accounts/nowhere", "no Terraform files"),
        # The key of this one doesn't hold its folder name, so there is no telling what the new key should be.
        ("accounts/one/shop", "accounts/one/dns", "backend.tf by hand"),
    ):
        assert stack.main(["new", folder, "--from", source]) == 1
        assert why in capsys.readouterr().err
    assert not (project / "accounts/one/shop").exists()


# A stand-in that stops the way Terraform does: when it's asked to, and only once it has saved its state.
SLOW_TO_STOP = """#!{python}
import pathlib, signal, sys, time
here = pathlib.Path(__file__).parent
def stop(*_):
    time.sleep(0.8)
    (here / "saved").touch()
    sys.exit(1)
for name in ("SIGINT", "SIGTERM"):
    signal.signal(getattr(signal, name), {handler})
(here / "started").touch()
time.sleep(30)
"""
unix_only = pytest.mark.skipif(os.name == "nt", reason="needs Unix signals")


def fake_terraform(folder: Path, handler: str = "stop") -> Path:
    folder.mkdir()
    program = folder / "terraform"
    program.write_text(SLOW_TO_STOP.format(python=sys.executable, handler=handler))
    program.chmod(0o755)
    return folder


@unix_only
@pytest.mark.parametrize("whole_group", [True, False])
def test_an_interrupted_apply_can_still_save_its_state(project: Path, tmp_path: Path, whole_group: bool) -> None:
    programs = fake_terraform(tmp_path / "bin")
    code = "import stack; stack.main(['apply', 'accounts/one/web'])"
    env = {**os.environ, "STACK_ROOT": str(project), "PATH": f"{programs}{os.pathsep}{os.environ['PATH']}"}
    env["PYTHONPATH"] = str(Path(stack.__file__).parent)
    child = subprocess.Popen(
        [sys.executable, "-c", code], cwd=project, env=env, start_new_session=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )  # fmt: skip
    while not (programs / "started").exists():
        time.sleep(0.05)
    if whole_group:
        os.killpg(child.pid, signal.SIGINT)  # What a terminal does when you press Ctrl-C.
    else:
        # A CI system that stops a job signals every process by itself.
        pids = subprocess.run(["pgrep", "-g", str(child.pid)], capture_output=True, encoding="utf-8", check=True)
        for pid in pids.stdout.split():
            os.kill(int(pid), signal.SIGTERM)
    text, _ = child.communicate(timeout=20)
    assert (programs / "saved").exists()
    assert "Traceback" not in text
    assert "was interrupted" in text


@unix_only
def test_a_command_that_takes_too_long_is_asked_to_stop_first(
    project: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(stack, "TIMEOUT", 1)
    programs = fake_terraform(tmp_path / "bin")
    monkeypatch.setenv("PATH", f"{programs}{os.pathsep}{os.environ['PATH']}")
    with pytest.raises(StackError, match="took more than 1 second"):
        stack.run("terraform", "apply", folder=project)
    assert (programs / "saved").exists()

    # One that won't stop is killed, so that a pipeline never hangs.
    monkeypatch.setattr(stack, "GRACE", 1)
    programs = fake_terraform(tmp_path / "stubborn", handler="signal.SIG_IGN")
    monkeypatch.setenv("PATH", f"{programs}{os.pathsep}{os.environ['PATH']}")
    with pytest.raises(StackError, match="took more than 1 second"):
        stack.run("terraform", "apply", folder=project)
    assert not (programs / "saved").exists()


def test_a_project_can_sit_inside_a_bigger_repository(
    project: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    inside = project / "infra/cloudflare"
    inside.mkdir(parents=True)
    for name in ("accounts", "modules"):
        (project / name).rename(inside / name)
    commit()
    monkeypatch.setattr(stack, "ROOT", inside)
    monkeypatch.chdir(inside)
    (inside / "accounts/one/dns/records.tf").write_text("")
    assert changed(capsys) == ["accounts/one/dns"]
    (inside / "modules/deep/main.tf").write_text("# changed\n")
    assert changed(capsys) == ["accounts/one/web"]
    (inside / "accounts/one/dns/backend.tf").unlink()
    commit()
    assert stack.main(["list", "--changed-since", "HEAD~1", "--only", "accounts/one"]) == 1
    assert "forget accounts/one/dns  # <reason>" in capsys.readouterr().err


def test_an_apply_can_be_run_again_after_it_stopped_partway(
    project: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    done = plan_check.Result(fingerprint="nothing left")
    left = plan_check.Result(fingerprint="two", lines={"Added": ["`x`"]})
    applied: list[str] = []

    def run(*words: str, folder: Path = project, **_: Any) -> tuple[int, str]:
        if words[1] == "apply":
            applied.append(folder.name)
        return 0, ""

    monkeypatch.setattr(stack, "make_plan", lambda s, lock: (done if s.name == "dns" else left, {}))
    monkeypatch.setattr(stack, "run", run)
    approved = project / "approved.json"
    # The first run applied dns, then failed on web.
    approved.write_text('{"accounts/one/dns": "one", "accounts/one/web": "two"}')
    assert stack.main(["apply", "--approved", str(approved), "--record", str(project / "records")]) == 0
    assert applied == ["web"]
    records = [json.loads(p.read_text()) for p in (project / "records").iterdir()]
    assert {r["stack"]: r["outcome"] for r in records} == {
        "accounts/one/dns": "nothing to do", "accounts/one/web": "applied",
    }  # fmt: skip
    # A plan that still does something has to be the approved one.
    approved.write_text('{"accounts/one/dns": "one", "accounts/one/web": "another"}')
    assert stack.main(["apply", "--approved", str(approved)]) == 1
    assert "isn't the plan that was approved" in capsys.readouterr().err


def test_a_copied_stack_leaves_the_imports_of_the_other_one(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    web = project / "accounts/one/web"
    (web / "backend.tf").write_text(S3 % "accounts/one/web")
    (web / "imports.tf").write_text('import {\n  to = cloudflare_dns_record.www\n  id = "1/2"\n}\n')
    assert stack.main(["new", "accounts/one/shop", "--from", "accounts/one/web"]) == 0
    assert not (project / "accounts/one/shop/imports.tf").exists()
    assert "imports.tf was left out" in capsys.readouterr().out
