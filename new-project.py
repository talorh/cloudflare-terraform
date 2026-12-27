#!/usr/bin/env python3
"""Make your own Cloudflare Terraform project from this repository.

  new-project.py ../my-cloudflare
  new-project.py ../our-cloudflare --template multi-account --ci gitlab --state hcp

It copies only what you need into a new folder: the template you choose, the shared modules, the tools, and the pipeline
for your CI system. The new folder doesn't depend on this one.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATES = HERE / "templates"
PIPELINES = {
    "github": {
        "github/terraform.yml": ".github/workflows/terraform.yml",
        "github/account.yml": ".github/workflows/account.yml",
        "github/drift.yml": ".github/workflows/drift.yml",
    },
    "gitlab": {"gitlab/gitlab-ci.yml": ".gitlab-ci.yml"},
    "azure": {"azure/azure-pipelines.yml": "azure-pipelines.yml"},
    "jenkins": {"jenkins/Jenkinsfile": "Jenkinsfile"},
    "none": {},
}
CODEOWNERS = {"github": ".github/CODEOWNERS", "gitlab": "CODEOWNERS"}
TOOLS = ("install_tools.py", "stack.py", "plan_check.py", "first_run.py", "state_backup.py")
ONLY = re.compile(r"(.*?) +(?:#|//|<!--) only: ([\w-]+)(?: -->)?")
IF = re.compile(r"\s*(?:#|//|<!--) if ([\w-]+)(?: -->)?")
END = re.compile(r"\s*(?:#|//|<!--) end(?: -->)?")
BACKEND = re.compile(r'terraform \{\n  backend "s3" \{\n    key = "([^"]+)/terraform\.tfstate"\n  \}\n\}')
MADE_FROM = "<!-- made from -->"
SKIP = shutil.ignore_patterns(".terraform", "*.tfstate*", "*.tfvars", "__pycache__", ".*_cache")


def source_address() -> str:
    """Return the web address this repository was cloned from, without any sign-in details, or nothing."""
    if not (HERE / ".git").exists() or not (git := shutil.which("git")):
        return ""
    try:
        done = subprocess.run(  # noqa: S603 - arguments are a list, and no shell runs
            [git, "-C", str(HERE), "config", "--get", "remote.origin.url"],
            capture_output=True, encoding="utf-8", timeout=10, check=False,
        )  # fmt: skip
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return web_address(done.stdout.strip())


def web_address(remote: str) -> str:
    """Turn a Git remote into a link for a browser. A remote can hold a password, so only the host and path are kept."""
    path = r"(?P<path>[\w.~-]+(?:/[\w.~-]+)+)/?"
    for start in (r"https://(?:[^@/\s]+@)?(?P<host>[\w.-]+)/", r"(?:ssh://)?git@(?P<host>[\w.-]+)[:/]"):
        found = re.fullmatch(start + path, remote)
        # A number first is a port, which a browser link wouldn't share.
        if found and not found.group("path").split("/")[0].isdigit():
            return f"https://{found.group('host')}/{found.group('path').removesuffix('.git')}"
    return ""


def made_from(template: str, ci: str, state: str) -> str:
    """Say where a project came from, so that its owner can find the guide and take a newer version later."""
    address = source_address()
    place = f"[this project]({address})" if address else "the cloudflare-terraform project"
    made = f"This was made with `new-project.py --template {template} --ci {ci} --state {state}`, from {place}."
    return f"{made} The full guide is there, with an example for each Cloudflare product."


def hcp_backend(key: str) -> str:
    """Name an HCP Terraform workspace after the folder, such as cloudflare-production-account."""
    name = re.sub(r"[^a-z0-9]+", "-", key.removeprefix("accounts/"))
    account = key.split("/")[1]
    return f"""terraform {{
  # The organisation comes from TF_CLOUD_ORGANIZATION.
  cloud {{
    workspaces {{
      name    = "cloudflare-{name}"
      project = "cloudflare-{account}"
    }}
  }}
}}"""


def adapt_stack(folder: Path, state: str) -> None:
    """Point the module paths at the new project, and choose where the state goes."""
    for path in folder.glob("*.tf"):
        text = path.read_text(encoding="utf-8")
        # The templates sit two folders deeper here than they do in a new project.
        text = re.sub(r'(source\s*=\s*")\.\./\.\./((?:\.\./)+modules/)', r"\1\2", text)
        if state == "hcp" and path.name == "backend.tf":
            text = text.replace(
                "# State goes to the bucket named in backend.hcl. The key",
                "# State goes to HCP Terraform. The workspace name",
            )
            text = BACKEND.sub(lambda m: hcp_backend(m.group(1)), text)
        path.write_text(text, encoding="utf-8")
    example = folder / "terraform.tfvars.example"
    if example.exists():
        example.rename(folder / "terraform.tfvars")


def build(target: Path, template: str, ci: str, state: str) -> None:
    choices = {template, ci, state, "none" if ci == "none" else "pipeline"}
    shutil.copytree(TEMPLATES / template, target, ignore=SKIP, dirs_exist_ok=True)
    shutil.copytree(HERE / "modules", target / "modules", ignore=SKIP)
    shutil.copytree(
        HERE / "discover", target / "discover", ignore=shutil.ignore_patterns("tests", "__pycache__", ".*_cache")
    )
    (target / "tools").mkdir()
    for name in TOOLS:
        shutil.copy2(HERE / "tools" / name, target / "tools" / name)
    for source, destination in PIPELINES[ci].items():
        (target / destination).parent.mkdir(parents=True, exist_ok=True)
        text = (TEMPLATES / "pipelines" / source).read_text(encoding="utf-8")
        (target / destination).write_text(keep_lines(text, choices), encoding="utf-8")
    for file in (TEMPLATES / "project-files").iterdir():
        name = file.name.replace("dot-", ".", 1)
        text = keep_lines(file.read_text(encoding="utf-8"), choices).replace(MADE_FROM, made_from(template, ci, state))
        (target / name).write_text(text, encoding="utf-8")

    owners = target / "CODEOWNERS"
    if owners.exists():
        if ci in CODEOWNERS:
            (target / CODEOWNERS[ci]).parent.mkdir(exist_ok=True)
            owners.rename(target / CODEOWNERS[ci])
        else:
            owners.unlink()
    for path in [p.parent for p in (target / "accounts").rglob("backend.tf")]:
        if state == "hcp" and path.name == "state":
            shutil.rmtree(path)
        else:
            adapt_stack(path, state)
    if state == "hcp":
        shutil.copytree(HERE / "hcp-terraform", target / "hcp-terraform", ignore=SKIP)
        shutil.rmtree(target / "hcp-terraform" / "tests")
        example = target / "hcp-terraform" / "terraform.tfvars.example"
        example.write_text(keep_lines(example.read_text(encoding="utf-8"), choices), encoding="utf-8")
        example.rename(example.with_suffix(""))
        (target / "tools" / "first_run.py").unlink()
        (target / "tools" / "state_backup.py").unlink()
        for path in (target / "accounts").rglob("backend.hcl.example"):
            path.unlink()
    drop_unused_modules(target)


def drop_unused_modules(target: Path) -> None:
    """Leave out the modules that no stack of this project calls, so there is less to read."""
    code = "".join(p.read_text(encoding="utf-8") for p in (target / "accounts").rglob("*.tf"))
    used = set(re.findall(r'/modules/([\w-]+)"', code))
    for module in (target / "modules").iterdir():
        if module.name not in used:
            shutil.rmtree(module)


def keep_lines(text: str, choices: set[str]) -> str:
    """Keep the parts meant for these choices.

    A line can end with `# only: hcp`. A block starts with `# if multi-account` and ends with `# end`, and can hold
    other blocks. In Markdown, the marks are HTML comments.
    """
    kept: list[str] = []
    blocks: list[bool] = []
    for line in text.splitlines():
        if start := IF.fullmatch(line):
            blocks.append(start.group(1) in choices)
        elif END.fullmatch(line):
            blocks.pop()
        elif all(blocks):
            only = ONLY.fullmatch(line)
            if not only:
                kept.append(line)
            elif only.group(2) in choices:
                kept.append(only.group(1))
    return "\n".join(kept) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Make your own Cloudflare Terraform project from this repository.")
    parser.add_argument("folder", type=Path, help="where to put it; the folder must be new or empty")
    parser.add_argument("--template", choices=("single-account", "multi-account"), default="single-account")
    parser.add_argument("--ci", choices=tuple(PIPELINES), default="github")
    parser.add_argument("--state", choices=("r2", "hcp"), default="r2", help="R2, or HCP Terraform (Terraform Cloud)")
    args = parser.parse_args(argv)
    target = args.folder.expanduser().resolve()
    if target.exists() and any(target.iterdir()):
        print(f"Stopped: {target} isn't empty", file=sys.stderr)
        return 1
    if target == HERE or HERE in target.parents:
        print("Stopped: choose a folder outside this repository", file=sys.stderr)
        return 1
    build(target, args.template, args.ci, args.state)
    print(f"Made {target}\nNext: open {target / 'README.md'} and follow the steps.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
