#!/usr/bin/env python3
"""Check this whole repository. It needs no Cloudflare account.

  check.py               run every check, and skip the ones whose program isn't installed
  check.py --strict      fail if a program is missing, as CI does
  check.py links tables  run only these

The Python tools come from uv, at the versions below. Terraform and TFLint come from install_tools.py.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterable, Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "terraform-plugins"
SKIP = {".git", ".terraform", ".cache", ".bin", ".venv", ".mypy_cache", ".pytest_cache", ".ruff_cache", "__pycache__"}
WORKERS = 6
RUFF, MYPY, PYTEST = "ruff@0.17.8", "mypy@2.5.0", "pytest@9.2.0"
SCHEMAS, WORKFLOWS, ACTIONS, SHELL = (
    "check-jsonschema@0.40.0", "zizmor@1.33.1", "actionlint-py==1.7.12.25", "shellcheck-py==0.12.0.1",
)  # fmt: skip
PYTHON = ("new-project.py", "discover", "tools", "tests")
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
HEADING = re.compile(r"^#{1,6} +(.+?) *$", re.M)
FENCE = re.compile(r"^ *```.*?^ *```", re.M | re.S)
# IDs that Cloudflare gives the same rulesets and rules in every account, so they aren't anyone's own.
SHARED_IDS = ROOT / "tools" / "shared-ids.txt"
LONG_ID = re.compile(r"(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])")
EMAIL = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")
FAKE_DOMAINS = re.compile(r"(^|\.)(example\.(com|net|org|test)|example|test|invalid)$")


class Failed(Exception):
    """A check found something."""


class Missing(Exception):
    """A program that a check needs isn't installed."""


def run(*words: str, folder: Path = ROOT, env: dict[str, str] | None = None, stdin: str | None = None) -> str:
    program = shutil.which(words[0])
    if not program:
        raise Missing(words[0])
    done = subprocess.run(  # noqa: S603 - arguments are a list, and no shell runs
        [program, *words[1:]], cwd=folder, env={**os.environ, **(env or {})}, input=stdin, check=False, timeout=900,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )  # fmt: skip
    if done.returncode:
        raise Failed(f"{' '.join(words[:4])}:\n{done.stdout.strip()}")
    return done.stdout


def files(*patterns: str) -> Iterator[Path]:
    for pattern in patterns:
        for path in sorted(ROOT.rglob(pattern)):
            if path.is_file() and not SKIP & set(path.relative_to(ROOT).parts):
                yield path


def name(path: Path) -> str:
    return path.relative_to(ROOT).as_posix() if ROOT in path.parents else f"copy of {path.name}"


def together(problems: Iterable[str]) -> None:
    if text := "\n".join(problems):
        raise Failed(text)


def check_format() -> None:
    """Terraform files are formatted, and so are the example values."""
    run("terraform", "fmt", "-check", "-diff", "-recursive")
    together(
        f"{name(path)} needs terraform fmt"
        for path in files("*.tfvars.example")
        if "# if " not in (text := path.read_text(encoding="utf-8"))
        and "# only: " not in text
        and run("terraform", "fmt", "-", stdin=text) != text
    )


def check_root(root: Path, env: dict[str, str]) -> str | None:
    words = ["terraform", "test"]
    # The tests of the templates and of HCP Terraform set their own values.
    if root.parent == ROOT / "examples":
        words.append("-var-file=terraform.tfvars.example")
    try:
        run("terraform", "init", "-backend=false", "-lockfile=readonly", "-no-color", folder=root, env=env)
        shown = run("terraform", "validate", "-no-color", folder=root, env=env)
        if "Warning" in shown:
            return f"{name(root)}:\n{shown}"
        run(*words, "-no-color", folder=root, env=env)
    except Failed as err:
        return f"{name(root)}: {err}"
    return None


def check_terraform() -> None:
    """Every example, module and template is valid without warnings, and passes its tests."""
    roots = [path.parent for path in files("terraform.tf")]
    CACHE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as data:

        def env(root: Path) -> dict[str, str]:
            # Keep Terraform's files out of the examples, and download each provider once.
            return {"TF_DATA_DIR": str(Path(data) / name(root)), "TF_PLUGIN_CACHE_DIR": str(CACHE)}

        # Two downloads into one cache can clash, so fill it first.
        for root in (ROOT / "examples" / "zone", ROOT / "hcp-terraform"):
            run("terraform", "init", "-backend=false", "-lockfile=readonly", folder=root, env=env(root))
        # The setup of HCP Terraform reads the accounts beside it, so give a copy the ones of both templates.
        hcp = Path(shutil.copytree(ROOT / "hcp-terraform", Path(data) / "hcp" / "hcp-terraform"))
        for accounts in sorted((ROOT / "templates").glob("*/accounts")):
            shutil.copytree(accounts, hcp.parent / "accounts", dirs_exist_ok=True)
        roots[roots.index(ROOT / "hcp-terraform")] = hcp
        for place, root in enumerate(roots):
            # A module has no lock file, and Terraform would write one, so check a copy.
            if not (root / ".terraform.lock.hcl").exists():
                roots[place] = Path(shutil.copytree(root, Path(data) / "copies" / root.name))
                shutil.copy2(ROOT / "examples" / "zone" / ".terraform.lock.hcl", roots[place])
        with ThreadPoolExecutor(WORKERS) as pool:
            together(filter(None, pool.map(lambda root: check_root(root, env(root)), roots)))


def check_tflint() -> None:
    """TFLint finds nothing."""
    run("tflint", "--recursive", f"--config={ROOT / '.tflint.hcl'}", "--format=compact")


def check_tables() -> None:
    """The resource tables are current, and every resource type is covered."""
    run(sys.executable, "tools/write_tables.py", "--check")


def check_python() -> None:
    """The Python code is linted, formatted and typed."""
    run("uvx", RUFF, "check", *PYTHON)
    run("uvx", RUFF, "format", "--check", *PYTHON)
    run("uvx", MYPY, "--strict", "new-project.py", "discover/discover.py", *map(name, (ROOT / "tools").glob("*.py")))


def check_tests() -> None:
    """The tests pass, including one full run from an empty account to a restored backup."""
    run("uvx", PYTEST)


def anchors(path: Path) -> set[str]:
    text = FENCE.sub("", path.read_text(encoding="utf-8"))
    plain = (
        re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h).replace("`", "").replace("*", "") for h in HEADING.findall(text)
    )
    return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in plain}


def broken_links(path: Path) -> Iterator[str]:
    for link in LINK.findall(FENCE.sub("", path.read_text(encoding="utf-8"))):
        target, _, anchor = link.partition("#")
        if "://" in target or target.startswith("mailto:"):
            continue
        other = (path.parent / target).resolve() if target else path
        if not other.exists():
            yield f"{name(path)} links to {link}, which isn't there"
        elif anchor and other.suffix == ".md" and anchor not in anchors(other):
            yield f"{name(path)} links to {link}, but there is no such heading"


def check_links() -> None:
    """Links between documents work. The ones in templates/project-files only exist in a new project."""
    together(p for path in files("*.md") if "project-files" not in path.parts for p in broken_links(path))


def check_private_data() -> None:
    """There are no real account IDs or email addresses."""
    shared = set(SHARED_IDS.read_text(encoding="utf-8").split())
    problems = []
    for path in files("*"):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for found in set(LONG_ID.findall(text)):
            # An ID made of one or two characters, or counting up, was made up.
            if len(set(found)) > 2 and found not in shared and not found.startswith("0123456789abcdef"):
                problems.append(f"{name(path)} has an ID that looks real: {found}")
        problems += [
            f"{name(path)} has an email address that looks real, at {domain}"
            for domain in set(EMAIL.findall(text))
            if not FAKE_DOMAINS.search(domain) and not re.fullmatch(r"v?[\d.]+", domain)
        ]
    together(problems)


def check_projects() -> None:
    """A new project's pipeline files are valid, for every choice."""
    kinds = {
        "github": ("vendor.github-workflows", ".github/workflows/*.yml", []),
        "gitlab": ("vendor.gitlab-ci", ".gitlab-ci.yml", ["--data-transform", "gitlab-ci"]),
        "azure": ("vendor.azure-pipelines", "azure-pipelines.yml", ["--data-transform", "azure-pipelines"]),
    }
    with tempfile.TemporaryDirectory() as temp:
        for ci, (schema, pattern, extra) in kinds.items():
            for template in ("single-account", "multi-account"):
                for state in ("r2", "hcp"):
                    folder = Path(temp) / f"{ci}-{template}-{state}"
                    choices = ("--template", template, "--ci", ci, "--state", state)
                    run(sys.executable, "new-project.py", str(folder), *choices)
                    found = sorted(folder.glob(pattern))
                    if ci == "azure":
                        # Azure takes true here, but its schema only knows text.
                        text = found[0].read_text(encoding="utf-8").replace("always: true", 'always: "true"')
                        found[0].write_text(text, encoding="utf-8")
                    words = ["--regex-variant", "python", *extra, "--builtin-schema", schema]
                    run("uvx", SCHEMAS, *words, *map(str, found))
                    if ci == "github":
                        check_workflows(folder, found)


def check_workflows(folder: Path, found: list[Path]) -> None:
    run("uvx", "--with", SHELL, "--from", ACTIONS, "actionlint", *map(str, found), folder=folder)
    run("uvx", WORKFLOWS, "--offline", "--quiet", "--min-severity=medium", *map(str, found), folder=folder)


def check_ci() -> None:
    """This repository's own workflows are valid and safe."""
    check_workflows(ROOT, sorted((ROOT / ".github" / "workflows").glob("*.yml")))


def check_policy() -> None:
    """The policy for HCP Terraform is valid. The tests compare its rules with plan_check.py."""
    run("opa", "check", "--strict", "hcp-terraform/policies/cloudflare.rego")
    run("opa", "fmt", "--fail", "--list", "hcp-terraform/policies/cloudflare.rego")


CHECKS = {
    "format": check_format,
    "terraform": check_terraform,
    "tflint": check_tflint,
    "tables": check_tables,
    "python": check_python,
    "tests": check_tests,
    "links": check_links,
    "private": check_private_data,
    "projects": check_projects,
    "ci": check_ci,
    "policy": check_policy,
}


def try_check(title: str) -> tuple[str, str, str]:
    started = time.monotonic()
    try:
        CHECKS[title]()
        result, detail = "ok", ""
    except Missing as err:
        result, detail = "skipped", f"{err} isn't installed"
    except (Failed, subprocess.TimeoutExpired) as err:
        result, detail = "FAILED", str(err)
    first = detail.partition("\n")[0]
    print(f"{result:8}{title:12}{time.monotonic() - started:5.0f}s  {first}", flush=True)
    return title, result, detail


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check this repository. It needs no Cloudflare account.")
    parser.add_argument("checks", nargs="*", metavar="check", help=f"only these: {', '.join(CHECKS)}")
    parser.add_argument("--strict", action="store_true", help="fail if a program is missing")
    args = parser.parse_args(argv)
    if unknown := set(args.checks) - set(CHECKS):
        parser.error(f"there is no check called {', '.join(sorted(unknown))}")
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(try_check, args.checks or CHECKS))
    for title, result, detail in results:
        if result == "FAILED":
            print(f"\n== {title}: {CHECKS[title].__doc__}\n{detail}")
    bad = {"FAILED", "skipped"} if args.strict else {"FAILED"}
    return 1 if any(result in bad for _, result, _ in results) else 0


if __name__ == "__main__":
    sys.exit(main())
