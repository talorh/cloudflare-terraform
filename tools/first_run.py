#!/usr/bin/env python3
"""Set up the R2 bucket that holds Terraform state for one account. You run it once for each account.

  first_run.py accounts/main

It goes one step at a time, and asks before it creates anything. If it stops, run it again: it carries on from there.

  1. Create the state bucket and its locked backup bucket, with state on this machine for now.
  2. Write backend.hcl, which tells every stack in the account where its state goes.
  3. Wait while you make an R2 key in the dashboard.
  4. Move this machine's state into the bucket, check it, and delete the local copy.

The guide shows the same steps by hand.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import stack
from stack import StackError, run

OVERRIDE = """# Written by first_run.py. It keeps state on this machine until the bucket exists, and is then deleted.
terraform {
  backend "local" {}
}
"""


def say(step: int, text: str) -> None:
    print(f"\nStep {step} of 4. {text}", flush=True)


def has_changes(folder: Path, *words: str) -> bool:
    code, _ = run("terraform", "plan", "-detailed-exitcode", *words, folder=folder, ok=(0, 2))
    return code == 2


def create_buckets(folder: Path, override: Path) -> None:
    if not (folder / "terraform.tfvars").exists():
        raise StackError(
            f"{stack.name_of(folder)} needs a terraform.tfvars file with your account_id and a bucket_name"
        )
    if not os.environ.get("CLOUDFLARE_API_TOKEN"):
        raise StackError("set CLOUDFLARE_API_TOKEN to an API token that has Workers R2 Storage set to Edit")
    override.write_text(OVERRIDE, encoding="utf-8")
    run("terraform", "init", "-lockfile=readonly", "-reconfigure", folder=folder)
    try:
        if not has_changes(folder, f"-out={stack.PLAN_FILE}"):
            print("The buckets are already there.")
            return
        run("terraform", "show", stack.PLAN_FILE, folder=folder, show=True)
        if not stack.confirm(folder):
            raise StackError("you didn't type yes, so nothing was created")
        run("terraform", "apply", stack.PLAN_FILE, folder=folder, show=True)
    finally:
        stack.discard_plan(folder)


def write_backend_config(folder: Path) -> Path:
    path = folder.parent / "backend.hcl"
    _, text = run("terraform", "output", "-raw", "backend_hcl", folder=folder)
    if path.exists():
        print(f"{stack.name_of(path)} is already there, so it was left alone.")
    else:
        path.write_text(text, encoding="utf-8")
        print(f"Wrote {stack.name_of(path)}. Commit it: it holds no secrets.")
    return path


def have_keys() -> bool:
    return bool(os.environ.get("AWS_ACCESS_KEY_ID") and os.environ.get("AWS_SECRET_ACCESS_KEY"))


def explain_keys(folder: Path) -> None:
    print(
        f"""
Make a key that can use only these two buckets:

  a. Open https://dash.cloudflare.com/?to=/:account/r2/api-tokens and choose Create Account API token.
  b. Permission: Object Read & Write.
  c. Apply to specific buckets only: the state bucket and its -backup bucket.
  d. Give it an end date, and create it.
  e. Put the two values in your shell. Don't write them in a file here:

       export AWS_ACCESS_KEY_ID=...
       export AWS_SECRET_ACCESS_KEY=...

Then run this again: python3 tools/first_run.py {stack.name_of(folder.parent)}"""
    )


def move_state(folder: Path, config: Path, override: Path) -> None:
    # Terraform ignores the file under this name. If anything stops this run, even a power cut, the file is still here,
    # and the next run puts the local state back in charge.
    moving = override.with_suffix(".moving")
    override.replace(moving)
    run(
        "terraform", "init", "-lockfile=readonly", "-migrate-state", "-force-copy",
        f"-backend-config={config}", folder=folder,
    )  # fmt: skip
    if has_changes(folder):
        raise StackError("the state in the bucket doesn't match what exists. The local copy is still here")
    for name in ("terraform.tfstate", "terraform.tfstate.backup"):
        (folder / name).unlink(missing_ok=True)
    moving.unlink()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Set up the R2 bucket that holds Terraform state for one account.")
    parser.add_argument("account", help="the account's folder, such as accounts/main")
    args = parser.parse_args(argv)
    folder = stack.ROOT / args.account / "state"
    override = folder / "backend_override.tf"
    try:
        stack.check_copies()
        if not (folder / "backend.tf").exists():
            raise StackError(f"{args.account} has no state folder")
        if override.with_suffix(".moving").exists():
            override.with_suffix(".moving").replace(override)
        if (folder.parent / "backend.hcl").exists() and not override.exists():
            print(f"{args.account} is already set up. To check it: python3 tools/stack.py plan {args.account}/state")
            return 0
        say(1, "Create the state bucket and its backup bucket.")
        create_buckets(folder, override)
        say(2, "Write backend.hcl.")
        config = write_backend_config(folder)
        say(3, "Get a key for the bucket.")
        if not have_keys():
            explain_keys(folder)
            return 0
        print("Found AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY.")
        say(4, "Move the state into the bucket.")
        move_state(folder, config, override)
        print(f"Done. State for {args.account} is in R2, and a new plan shows no changes.")
        print("Keep the two AWS values in your password vault. Every plan and apply from your own machine needs them.")
        others = [s for s in stack.all_stacks() if folder.parent in s.parents and s != folder]
        if others:
            print(f"Next: python3 tools/stack.py plan {stack.name_of(others[0])}")
    except StackError as err:
        print(f"Stopped: {err}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Stopped. Run it again to carry on.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
