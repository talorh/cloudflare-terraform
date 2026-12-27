#!/usr/bin/env python3
"""Plan and apply the Terraform folders in accounts/, the same way on a laptop and in every CI system.

  stack.py check                        format, validate and test everything; needs no account or token
  stack.py list  [--only accounts/production] [--changed-since origin/main]
  stack.py plan  <folder>...            show what would change; never changes anything
  stack.py apply <folder>...            show it, ask, then apply exactly that plan
  stack.py drift [--only <folder>]      find changes that were made outside Terraform
  stack.py new   <folder> --from <folder>   copy a stack, an example or a discovery, and give the copy its own state

A stack is a folder with a backend.tf file. It has its own state, so one apply can only touch one stack.

In CI, plan writes a fingerprint of every plan to a file. A person approves the plan, and apply then makes a new plan
and refuses to run it if the fingerprint is different. So nothing is applied that nobody saw, and no plan file, which
can hold secrets, is ever stored.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import plan_check

ROOT = Path(os.environ.get("STACK_ROOT", Path(__file__).resolve().parent.parent))
PLAN_FILE = ".terraform/stack.tfplan"
STATE_NAME = re.compile(r'^\s*(?:key|name)\s*=\s*"([^"]+)"', re.M)
ACCOUNT_ID = re.compile(r'^\s*account_id\s*=\s*"([0-9a-f]{32})"', re.M)
LOCAL_MODULE = re.compile(r'^\s*source\s*=\s*"(\.\.?/[^"]+)"', re.M)
TIMEOUT = 3600
GRACE = 600  # How many seconds a program that was asked to stop gets to finish.
# What stays behind when a stack is copied: its state, its plans, and the reasons for its own removals.
LEFT_BEHIND = (
    ".terraform",
    "*.tfstate*",
    "*.tfplan",
    "backend_override.*",
    "approvals.txt",
    "REPORT.md",
    ".discover.json",
)


class StackError(Exception):
    """Something stopped the run. The message says what to do."""


class Interrupted(StackError):
    """Someone pressed Ctrl-C, or the CI system stopped the job."""


def run(*words: str, folder: Path | None = None, ok: Iterable[int] = (0,), show: bool = False) -> tuple[int, str]:
    folder = folder or ROOT
    env = {**os.environ, "TF_IN_AUTOMATION": "1", "TF_INPUT": "0"}
    if words[0] == "terraform" and not (show and sys.stdout.isatty()):
        words = (*words[:2], "-no-color", *words[2:])
    program = shutil.which(words[0])
    if not program:
        raise StackError(f"{words[0]} isn't installed, or isn't on your PATH")
    child = subprocess.Popen(  # noqa: S603 - arguments are a list, and no shell runs
        [program, *words[1:]], cwd=folder, env=env, encoding="utf-8",
        stdout=None if show else subprocess.PIPE, stderr=subprocess.PIPE,
    )  # fmt: skip
    out, err = wait_for(child, f"{words[0]} {words[1]}")
    if child.returncode not in ok:
        raise StackError(f"{words[0]} {words[1]} failed in {name_of(folder)}:\n{err.strip()}")
    return child.returncode, out or ""


def wait_for(child: subprocess.Popen[str], title: str) -> tuple[str, str]:
    """Wait for a program to end, and let it stop by itself if someone interrupts it.

    Terraform saves its state and takes off the lock before it stops. If it's killed first, it loses track of what it
    just made, and the lock stays.
    """
    limit, stop = TIMEOUT, child.terminate
    problem: StackError | None = None
    while True:
        try:
            out, err = child.communicate(timeout=limit)
        except KeyboardInterrupt:
            # The program was told as well, so only wait for it. Telling it twice makes Terraform stop at once.
            print(f"Stopping. Waiting for {title} to finish safely.", file=sys.stderr, flush=True)
            limit, problem = GRACE, Interrupted(f"{title} was interrupted. Plan again to see what's left to do")
        except subprocess.TimeoutExpired:
            problem = problem or StackError(f"{title} took more than {TIMEOUT} seconds")
            stop()
            limit, stop = GRACE, child.kill
        else:
            if problem:
                raise problem
            return out, err


def interrupt(*_: Any) -> None:
    """Treat a CI system that stops the job like someone who presses Ctrl-C."""
    raise KeyboardInterrupt


def name_of(folder: Path) -> str:
    """Name a folder the same way on every system, such as accounts/production/account."""
    return folder.resolve().relative_to(ROOT.resolve()).as_posix()


def all_stacks() -> list[Path]:
    found = (ROOT / "accounts").rglob("backend.tf")
    return sorted(p.parent for p in found if ".terraform" not in p.parts)


def check_copies() -> None:
    """Refuse a stack that was copied but not fully changed. It could undo another stack or change the wrong account."""
    states: dict[str, str] = {}
    ids: dict[str, str] = {}
    for stack in all_stacks():
        name = name_of(stack)
        account = "/".join(name.split("/")[:2])
        if state := STATE_NAME.search((stack / "backend.tf").read_text(encoding="utf-8")):
            if other := states.get(state.group(1)):
                raise StackError(
                    f"{other} and {name} both keep their state in {state.group(1)}. Give the new one its own name in "
                    "backend.tf"
                )
            states[state.group(1)] = name
        values = stack / "terraform.tfvars"
        found = ACCOUNT_ID.search(values.read_text(encoding="utf-8")) if values.exists() else None
        if not found or not found.group(1).strip("0"):
            continue
        other = ids.setdefault(found.group(1), account)
        if other != account:
            raise StackError(f"{other} and {account} have the same account_id in terraform.tfvars. Each needs its own")
        if len({i for i, owner in ids.items() if owner == account}) > 1:
            raise StackError(f"{account} has more than one account_id in its terraform.tfvars files. Use one")


def backend_config(stack: Path) -> Path | None:
    """Find the backend.hcl for a stack: the nearest one above it. HCP Terraform doesn't use one."""
    for folder in stack.resolve().parents:
        if (folder / "backend.hcl").exists():
            return folder / "backend.hcl"
        if folder == ROOT.resolve():
            break
    return None


def uses_hcp(stack: Path) -> bool:
    return bool(re.search(r"^\s*cloud\s*\{", (stack / "backend.tf").read_text(encoding="utf-8"), re.M))


def workspace(name: str) -> str:
    """Name an HCP Terraform workspace after a stack, such as cloudflare-production-account."""
    return "cloudflare-" + re.sub(r"[^a-z0-9]+", "-", name.removeprefix("accounts/"))


def renamed_backend(stack: Path, new: str) -> str | None:
    """Return a stack's backend.tf with the state named after another stack, or None if it isn't named after its own."""
    old, text = name_of(stack), (stack / "backend.tf").read_text(encoding="utf-8")
    if uses_hcp(stack):
        if f'"{workspace(old)}"' not in text:
            return None
        text = text.replace(f'"{workspace(old)}"', f'"{workspace(new)}"')
        return text.replace(f'"cloudflare-{old.split("/")[1]}"', f'"cloudflare-{new.split("/")[1]}"')
    return text.replace(f'"{old}/', f'"{new}/') if f'"{old}/' in text else None


def inputs(folder: Path) -> set[Path]:
    """List the folders a stack is built from: itself and the local modules it calls."""
    seen: set[Path] = set()
    todo = [folder.resolve()]
    while todo:
        current = todo.pop()
        if current in seen:
            continue
        seen.add(current)
        for file in current.glob("*.tf"):
            todo += [(current / s).resolve() for s in LOCAL_MODULE.findall(file.read_text(encoding="utf-8"))]
    return seen


def changed_stacks(stacks: list[Path], base: str) -> list[Path]:
    """Keep the stacks whose files, modules or backend settings changed since a commit."""
    if re.fullmatch(r"0*", base):
        return stacks  # A new branch has no earlier commit to compare with, so take everything.
    _, text = run("git", "diff", "--name-only", "-z", f"{base}...HEAD", "--")
    # Git names files from the top of the repository, and this project may be in a folder of a bigger one.
    _, up = run("git", "rev-parse", "--show-cdup")
    top = ROOT / up.strip()
    files = [(top / name).resolve() for name in text.split("\0") if name]
    keep = []
    for stack in stacks:
        folders, config = inputs(stack), backend_config(stack)
        if any(folders & set(file.parents) or file == config for file in files):
            keep.append(stack)
    return keep


def check_deleted(only: str | None, base: str) -> None:
    """Refuse to lose track of a stack. When its folder goes, what it made stays in Cloudflare."""
    if re.fullmatch(r"0*", base):
        return
    _, text = run(
        "git", "diff", "--relative", "--no-renames", "--diff-filter=D", "--name-only", "-z", f"{base}...HEAD", "--",
        "accounts",
    )  # fmt: skip
    states = {(s / "backend.tf").read_text(encoding="utf-8") for s in all_stacks()}
    approved = plan_check.read_approvals(ROOT / "approvals.txt")
    for file in (Path(name) for name in text.split("\0") if name):
        name = file.parent.as_posix()
        if file.name != "backend.tf" or not f"{name}/".startswith(f"{only or name}/".replace("//", "/")):
            continue
        _, old = run("git", "show", f"{base}:./{file.as_posix()}")
        finding = plan_check.Finding("forget", name)
        if old not in states and finding not in approved:
            raise StackError(
                f"{name} was deleted, but what it made is still in Cloudflare. Remove its resources first, in a change "
                f"of their own. Then add this line to approvals.txt at the top of this project: {finding}  # <reason>"
            )


def choose(args: argparse.Namespace) -> list[Path]:
    stacks = all_stacks()
    if getattr(args, "folders", None):
        wanted = [Path(f).resolve() for f in args.folders]
        if unknown := [str(f) for f in wanted if f not in [s.resolve() for s in stacks]]:
            raise StackError(f"not a stack, because it has no backend.tf: {', '.join(unknown)}")
        return wanted
    if args.only:
        top = (ROOT / args.only).resolve()
        if not top.is_dir():
            raise StackError(f"there is no folder {args.only}")
        stacks = [s for s in stacks if top == s.resolve() or top in s.resolve().parents]
    if args.changed_since is None:
        return stacks
    check_deleted(args.only, args.changed_since)
    return changed_stacks(stacks, args.changed_since)


def init(stack: Path) -> None:
    words = ["terraform", "init", "-lockfile=readonly"]
    if not uses_hcp(stack):
        config = backend_config(stack)
        if not config:
            raise StackError(f"there is no backend.hcl above {name_of(stack)}. Run first_run.py for its account first")
        words += ["-reconfigure", f"-backend-config={config}"]
    run(*words, folder=stack)


def make_plan(stack: Path, lock: bool) -> tuple[plan_check.Result, dict[str, Any]]:
    """Plan a stack, leaving the plan file in place, and check it."""
    init(stack)
    words = ["terraform", "plan", f"-out={PLAN_FILE}"]
    # Read-only credentials can't take the lock. Planning only reads, so it doesn't need it.
    if not lock:
        words.append("-lock=false")
    run(*words, folder=stack)
    _, text = run("terraform", "show", "-json", PLAN_FILE, folder=stack)
    plan = json.loads(text)
    return plan_check.check(plan, plan_check.read_approvals(stack / "approvals.txt")), plan


def discard_plan(stack: Path) -> None:
    (stack / PLAN_FILE).unlink(missing_ok=True)


def report(text: str, summary_file: str | None) -> None:
    print(text, flush=True)
    if summary_file:
        with Path(summary_file).open("a", encoding="utf-8") as file:
            file.write(text + "\n")


def command_list(args: argparse.Namespace) -> int:
    print("\n".join(name_of(s) for s in choose(args)))
    return 0


def check_folder(folder: Path) -> str | None:
    """Validate and test one folder, and return what went wrong."""
    # After a plan, Terraform remembers the backend here and wants its credentials. Checks need none, so hide it.
    remembered, hidden = folder / ".terraform/terraform.tfstate", folder / ".terraform/terraform.tfstate.hidden"
    if remembered.exists():
        remembered.replace(hidden)
    try:
        run("terraform", "init", "-backend=false", "-lockfile=readonly", folder=folder)
        run("terraform", "validate", folder=folder)
        run("terraform", "test", folder=folder)
    except StackError as err:
        return str(err)
    finally:
        if hidden.exists():
            hidden.replace(remembered)
    return None


def command_check(_: argparse.Namespace) -> int:
    problems = []
    code, text = run("terraform", "fmt", "-check", "-recursive", ok=(0, 3))
    if code:
        problems.append(f"run terraform fmt -recursive, because these need it:\n{text.strip()}")
    if shutil.which("tflint"):
        code, text = run("tflint", "--recursive", f"--config={ROOT / '.tflint.hcl'}", "--format=compact", ok=(0, 2))
        if code:
            problems.append(f"tflint found:\n{text.strip()}")
    else:
        print("tflint isn't installed, so that check was skipped.")
    # The first one goes alone. If you share a plugin cache between folders, it downloads the provider into it, and two
    # downloads at once would clash. The rest can then go side by side.
    folders = all_stacks()
    with ThreadPoolExecutor(4) as pool:
        for group in (folders[:1], folders[1:]):
            for folder, problem in zip(group, pool.map(check_folder, group)):
                print(f"{'FAILED' if problem else 'ok':6} {name_of(folder)}")
                if problem:
                    problems.append(problem)
    if problems:
        raise StackError("\n\n".join(problems))
    return 0


def command_plan(args: argparse.Namespace) -> int:
    fingerprints: dict[str, str] = {}
    refused = []
    stacks = choose(args)
    if not stacks:
        report("No stack changed, so there is nothing to plan.", args.summary)
    for stack in stacks:
        try:
            result, _ = make_plan(stack, lock=False)
            if not result.is_empty:
                run("terraform", "show", PLAN_FILE, folder=stack, show=True)
        finally:
            discard_plan(stack)
        report(plan_check.summary(name_of(stack), result), args.summary)
        if result.missing:
            refused.append(name_of(stack))
        elif not result.is_empty:
            fingerprints[name_of(stack)] = result.fingerprint
    if args.fingerprints:
        args.fingerprints.write_text(json.dumps(fingerprints, indent=2) + "\n", encoding="utf-8")
    if refused:
        raise StackError(f"these plans need a line in approvals.txt: {', '.join(refused)}")
    return 0


def confirm(stack: Path) -> bool:
    if not sys.stdin.isatty():
        raise StackError("nobody is here to approve this. In CI, pass --approved with the file that plan wrote")
    return input(f"Apply this to {name_of(stack)}? Type yes: ").strip() == "yes"


def write_record(folder: Path, stack: Path, result: plan_check.Result, started: str, outcome: str) -> None:
    """Keep evidence of the apply. It holds no values, so it's safe to store with the build."""
    record = {
        "stack": name_of(stack),
        "outcome": outcome,
        "started": started,
        "finished": now(),
        "commit": os.environ.get("GITHUB_SHA") or run("git", "rev-parse", "HEAD", ok=(0, 128))[1].strip(),
        "run": os.environ.get("RUN_URL", ""),
        "started_by": os.environ.get("RUN_ACTOR", ""),
        "fingerprint": result.fingerprint,
        "counts": result.counts,
        "changes": result.lines,
        "approvals": {str(f): why for f, why in result.approved.items()},
    }
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name_of(stack).replace('/', '_')}.json"
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def command_apply(args: argparse.Namespace) -> int:
    approved = json.loads(args.approved.read_text(encoding="utf-8")) if args.approved else None
    stacks = choose(args)
    if approved is not None:
        # Apply what was approved, even if this job would work out a different list.
        known = {name_of(s): s for s in all_stacks()}
        stacks = [known[name] for name in approved if name in known and known[name] in stacks]
    for stack in stacks:
        apply_one(stack, approved, args)
    return 0


def apply_one(stack: Path, approved: dict[str, str] | None, args: argparse.Namespace) -> None:
    started, name = now(), name_of(stack)
    try:
        result, _ = make_plan(stack, lock=True)
        report(plan_check.summary(name, result), args.summary)
        if result.missing:
            raise StackError(f"{name} needs a line in approvals.txt")
        # Nothing is left to do. That's normal for a stack that was done before an earlier try stopped at a later one.
        if result.is_empty:
            if approved is not None and args.record:
                write_record(args.record, stack, result, started, "nothing to do")
            return
        if approved is not None and approved[name] != result.fingerprint:
            raise StackError(
                f"{name} isn't the plan that was approved, because something changed since. Nothing was applied to it. "
                "Run the pipeline again and approve the new plan"
            )
        if approved is None:
            run("terraform", "show", PLAN_FILE, folder=stack, show=True)
            if not confirm(stack):
                raise StackError("you didn't type yes, so nothing was applied")
        outcome = "failed"
        try:
            run("terraform", "apply", PLAN_FILE, folder=stack, show=True)
            outcome = "applied"
        except Interrupted:
            outcome = "interrupted"
            raise
        finally:
            if args.record:
                write_record(args.record, stack, result, started, outcome)
    finally:
        discard_plan(stack)
    code, _ = run("terraform", "plan", "-detailed-exitcode", folder=stack, ok=(0, 2))
    if code == 2:
        report(f"{name} was applied, but a new plan still shows changes. Run plan to see them.", args.summary)
    else:
        report(f"{name} was applied, and a new plan shows no changes.", args.summary)


def command_new(args: argparse.Namespace) -> int:
    """Copy a stack, an example or a discovered folder into accounts/, and name its state after the new folder."""
    target, source = Path(args.folder).resolve(), Path(args.source).resolve()
    inside = ROOT.resolve() in target.parents
    name = name_of(target) if inside else args.folder
    if not inside or not name.startswith("accounts/") or name.count("/") < 2:
        raise StackError(f"a stack goes in accounts/<account>/<name>, and {args.folder} isn't there")
    if target.exists():
        raise StackError(f"{name} is already there")
    if not source.is_dir() or not any(source.glob("*.tf")):
        raise StackError(f"{args.source} has no Terraform files to copy")
    # A discovery has no backend.tf, so use the settings of a stack in the same account, or of any other.
    account = (ROOT / "accounts" / name.split("/")[1]).resolve()
    others = sorted(all_stacks(), key=lambda s: account not in s.resolve().parents)
    is_stack = (source / "backend.tf").exists()
    backends = ((s, renamed_backend(s, name)) for s in ([source] if is_stack else others))
    model, backend = next(((s, text) for s, text in backends if text), (None, None))
    if not model or not backend:
        raise StackError(
            f"couldn't tell what to call the state of {name}. Copy the folder and write its backend.tf by hand, with a "
            "key that no other stack uses"
        )
    # The imports in a stack are for what that stack manages. Two stacks must not manage the same thing.
    imports = is_stack and (source / "imports.tf").exists()
    left_behind = (*LEFT_BEHIND, "imports.tf") if is_stack else LEFT_BEHIND
    shutil.copytree(source, target, ignore=shutil.ignore_patterns(*left_behind))
    (target / "backend.tf").write_text(backend, encoding="utf-8")
    lock = model / ".terraform.lock.hcl"
    if not is_stack and lock.exists():
        # A discovery's lock file is for the machine it ran on. A stack's covers every system.
        shutil.copy2(lock, target)
    # An example comes with made-up values. Terraform and its tests only read them from terraform.tfvars.
    example, values = target / "terraform.tfvars.example", target / "terraform.tfvars"
    was_example = example.exists() and not values.exists()
    if was_example:
        example.rename(values)
    try:
        check_copies()
    except StackError:
        shutil.rmtree(target)
        raise
    print(f"Made {name}, with its own state.")
    if imports:
        print("imports.tf was left out, because it takes over things that belong to the other stack.")
    if is_stack or was_example:
        print(f"Put your own values in {name}/terraform.tfvars before you plan it.")
    if uses_hcp(target):
        print("Apply the hcp-terraform folder again, which creates its workspace.")
    print(f"Next: python3 tools/stack.py plan {name}")
    return 0


def command_drift(args: argparse.Namespace) -> int:
    """Exit with 2 if Cloudflare no longer matches the code, and 1 if a stack couldn't be checked."""
    drifted, failed = [], []
    for stack in choose(args):
        name = name_of(stack)
        try:
            result, _ = make_plan(stack, lock=False)
        except Interrupted:
            raise
        except StackError as err:
            failed.append(name)
            report(f"## {name}\n\nCouldn't check it: {err}\n", args.summary)
            continue
        finally:
            discard_plan(stack)
        if not result.is_empty:
            drifted.append(name)
            report(plan_check.summary(name, result), args.summary)
    report(f"{len(drifted)} drifted, {len(failed)} couldn't be checked.", args.summary)
    return 1 if failed else 2 if drifted else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Plan and apply the Terraform folders in accounts/.")
    commands = parser.add_subparsers(dest="command", required=True)
    many = argparse.ArgumentParser(add_help=False)
    many.add_argument("--only", metavar="FOLDER", help="only the stacks inside this folder")
    many.add_argument("--changed-since", metavar="COMMIT", help="only the stacks that changed since this commit")
    many.add_argument("--summary", metavar="FILE", help="also add the summary to this file")
    some = argparse.ArgumentParser(add_help=False)
    some.add_argument("folders", nargs="*", help="the stacks; leave it out to use --only or take all of them")

    commands.add_parser("check", help="format, validate and test everything").set_defaults(run=command_check)
    commands.add_parser("list", parents=[many], help="list the stacks").set_defaults(run=command_list)
    plan = commands.add_parser("plan", parents=[many, some], help="show what would change")
    plan.add_argument("--fingerprints", type=Path, metavar="FILE", help="write the fingerprint of each plan here")
    plan.set_defaults(run=command_plan)
    apply = commands.add_parser("apply", parents=[many, some], help="apply after approval")
    apply.add_argument("--approved", type=Path, metavar="FILE", help="the fingerprints that were approved")
    apply.add_argument("--record", type=Path, metavar="FOLDER", help="keep a record of each apply here")
    apply.set_defaults(run=command_apply)
    drift = commands.add_parser("drift", parents=[many, some], help="find changes made outside Terraform")
    drift.set_defaults(run=command_drift)
    new = commands.add_parser("new", help="copy a stack, an example or a discovery, and give the copy its own state")
    new.add_argument("folder", help="where the new stack goes, such as accounts/main/zones/example.com")
    new.add_argument(
        "--from", dest="source", required=True, metavar="FOLDER", help="the stack, example or discovery to copy"
    )
    new.set_defaults(run=command_new)

    args = parser.parse_args(argv)
    if args.command == "apply" and not args.approved and not args.folders:
        parser.error("name the folder to apply")
    signal.signal(signal.SIGTERM, interrupt)
    try:
        check_copies()
        return int(args.run(args))
    except (StackError, plan_check.PlanError) as err:
        print(f"Stopped: {err}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Stopped.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
