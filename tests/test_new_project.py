from __future__ import annotations

import importlib.util
import itertools
import os
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("new_project", ROOT / "new-project.py")
assert spec and spec.loader
new_project = importlib.util.module_from_spec(spec)
spec.loader.exec_module(new_project)

CHOICES = list(itertools.product(("single-account", "multi-account"), new_project.PIPELINES, ("r2", "hcp")))


@pytest.mark.parametrize(("template", "ci", "state"), CHOICES)
def test_every_choice_makes_a_complete_project(tmp_path: Path, template: str, ci: str, state: str) -> None:
    target = tmp_path / "project"
    assert new_project.main([str(target), f"--template={template}", f"--ci={ci}", f"--state={state}"]) == 0
    files = {p.relative_to(target).as_posix(): p for p in target.rglob("*") if p.is_file()}
    text = {name: p.read_text(encoding="utf-8") for name, p in files.items()}

    assert f"`new-project.py --template {template} --ci {ci} --state {state}`" in text["README.md"]
    assert "<!--" not in text["README.md"]
    for wanted in ("README.md", "AGENTS.md", ".gitignore", ".tflint.hcl", "tools/stack.py", "discover/catalogue.json"):
        assert wanted in files
    assert not [name for name in files if name.endswith(".tfvars.example") or "/dot-" in name]
    marks = re.compile(r"(#|//|<!--) (only: |if |end$|end -->)")
    assert not [name for name, body in text.items() if not name.endswith(".py") and marks.search(body)]

    # The note for people who read the README's own template in this repository stays here.
    assert "This is the template" not in text["README.md"]

    # It has only the modules its stacks use, so there is nothing to read that nothing calls.
    stack_code = [body for name, body in text.items() if name.startswith("accounts/") and name.endswith(".tf")]
    used = {module for body in stack_code for module in re.findall(r'/modules/([\w-]+)"', body)}
    assert {name.split("/")[1] for name in files if name.startswith("modules/")} == used

    # Leaving out a block doesn't leave a gap.
    assert not [name for name, body in text.items() if not name.endswith(".py") and "\n\n\n" in body]

    # Every module path and every link in the documents leads somewhere.
    for name, path in files.items():
        if name.endswith(".tf"):
            for source in re.findall(r'source\s*=\s*"(\.[^"]+)"', text[name]):
                assert (path.parent / source).is_dir(), (name, source)
        if name.endswith(".md"):
            for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", text[name]):
                assert (path.parent / link).exists(), (name, link)
            for tool in re.findall(r"python3 ((?:tools|discover)/\w+\.py)", text[name]):
                assert tool in files, (name, tool)

    stacks = [name for name in files if name.endswith("backend.tf")]
    places = [re.search(r'(?:key|name) += "([^"]+)"', text[name]) for name in stacks]
    assert stacks and all(places) and len({m.group(1) for m in places if m}) == len(stacks)
    assert ("hcp-terraform/workspaces.tf" in files) == (state == "hcp")
    assert ("hcp-terraform/.terraform.lock.hcl" in files) == (state == "hcp")
    # Its test needs the accounts of both templates, so it can only pass in this repository.
    assert "hcp-terraform/tests/setup.tftest.hcl" not in files
    assert ("tools/first_run.py" in files) == (state == "r2")
    assert all(('backend "s3"' in text[name]) == (state == "r2") for name in stacks)
    if state == "r2":
        for name in stacks:
            assert f'"{name.removesuffix("backend.tf")}terraform.tfstate"' in text[name]


def test_refuses_a_folder_that_is_in_use(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "mine.txt").write_text("keep")
    assert new_project.main([str(tmp_path)]) == 1
    assert new_project.main([str(ROOT / "examples" / "new")]) == 1
    assert "isn't empty" in capsys.readouterr().err
    assert [p.name for p in tmp_path.iterdir()] == ["mine.txt"]


def make(folder: Path, *choices: str) -> Path:
    assert new_project.main([str(folder), *choices]) == 0
    return folder


@pytest.mark.parametrize(("ci", "place"), [("github", ".github/CODEOWNERS"), ("gitlab", "CODEOWNERS")])
def test_the_small_group_owns_every_approval(tmp_path: Path, ci: str, place: str) -> None:
    text = (make(tmp_path / "p", "--template=multi-account", f"--ci={ci}") / place).read_text(encoding="utf-8")
    lines = [line.split() for line in text.splitlines() if line.strip() and not line.startswith("#")]
    # The last line that matches a file decides, and this one matches in every folder.
    assert lines[-1] == ["approvals.txt", "@example/platform-leads"]


@pytest.mark.skipif(os.name == "nt", reason="needs bash")
def test_a_backup_that_fails_after_an_apply_fails_the_gitlab_job(tmp_path: Path) -> None:
    text = (make(tmp_path / "p", "--ci=gitlab") / ".gitlab-ci.yml").read_text(encoding="utf-8")
    # GitLab ignores how after_script ends.
    assert "after_script:" not in text
    script = text.partition("\napply:\n")[2].partition("  script:\n")[2].partition("  artifacts:")[0]
    # A step can go on to the next line, which is then indented further.
    lines = script.replace("\n      ", " ").splitlines()
    steps = [line.strip()[2:] for line in lines if line.strip().startswith("- ")]
    # How the backup before, the apply and the backup after end, and how the job must end.
    for before, apply, after, job in ((0, 0, 0, 0), (0, 3, 0, 3), (0, 0, 1, 1), (0, 3, 1, 1), (1, 0, 0, 1)):
        stand_in = 'python3() { local code=${results[0]}; results=("${results[@]:1}"); return "$code"; }'
        job_script = "\n".join([f"results=({before} {apply} {after})", stand_in, *steps])
        done = subprocess.run(["bash", "-eo", "pipefail", "-c", job_script], check=False)
        assert done.returncode == job, (before, apply, after)


def test_keeps_the_lines_for_a_choice() -> None:
    text = "a\n# if r2\nb\n# if github\nc\n# end\n# end\nd  # only: hcp\ne  // only: r2\n| f | <!-- only: r2 -->\n"
    assert new_project.keep_lines(text, {"r2", "gitlab"}) == "a\nb\ne\n| f |\n"
    assert new_project.keep_lines(text, {"hcp", "github"}) == "a\nd\n"
    text = "# if multi-account\na  # only: multi-account\n# end\nb  <!-- only: multi-account -->\n"
    assert new_project.keep_lines(text, {"multi-account"}) == "a\nb\n"
    assert new_project.keep_lines(text, {"single-account"}) == "\n"


@pytest.mark.parametrize(
    ("remote", "link"),
    [
        ("https://github.com/example/terraform-examples.git", "https://github.com/example/terraform-examples"),
        ("git@git.example.com:example/terraform-examples.git", "https://git.example.com/example/terraform-examples"),
        ("ssh://git@git.example.com/platform/tools/cloudflare", "https://git.example.com/platform/tools/cloudflare"),
        # A password in the remote never reaches the README.
        (
            "https://someone:a-token@git.example.com/platform/cloudflare.git",
            "https://git.example.com/platform/cloudflare",
        ),
        ("ssh://git@git.example.com:2222/platform/cloudflare.git", ""),
        ("/home/someone/terraform-examples", ""),
        ("", ""),
    ],
)
def test_links_to_where_it_came_from_without_secrets(remote: str, link: str) -> None:
    assert new_project.web_address(remote) == link
