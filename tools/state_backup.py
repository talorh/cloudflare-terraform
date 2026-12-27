#!/usr/bin/env python3
"""Copy Terraform state from its R2 bucket to a backup bucket, and put a copy back when you need it.

  state_backup.py backup  accounts/production
  state_backup.py list    accounts/production [--stack accounts/production/account]
  state_backup.py restore accounts/production --backup <a name that list shows>

R2 has no object versioning, so a bad apply would otherwise overwrite the only copy. R2 makes each copy itself, so the
state, which can hold secrets, never passes through this machine. It reads the bucket and address from backend.hcl, and
the keys from AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(os.environ.get("STACK_ROOT", Path(__file__).resolve().parent.parent))
STATE = "terraform.tfstate"
TIMEOUT = 60
TRIES = 5
BUSY = {429, 500, 502, 503, 504}
EMPTY = hashlib.sha256(b"").hexdigest()


class BackupError(Exception):
    """The copy didn't happen. The message says why."""


def sign(key: bytes, text: str) -> bytes:
    return hmac.new(key, text.encode(), hashlib.sha256).digest()


def authorization(
    method: str, path: str, query: str, headers: dict[str, str], key_id: str, secret: str, region: str
) -> str:
    """Sign a request with AWS Signature Version 4, which is what R2 accepts."""
    stamp = headers["x-amz-date"]
    names = ";".join(sorted(headers))
    listed = "".join(f"{name}:{headers[name]}\n" for name in sorted(headers))
    request = "\n".join([method, path, query, listed, names, headers["x-amz-content-sha256"]])
    scope = f"{stamp[:8]}/{region}/s3/aws4_request"
    to_sign = "\n".join(["AWS4-HMAC-SHA256", stamp, scope, hashlib.sha256(request.encode()).hexdigest()])
    key = f"AWS4{secret}".encode()
    for part in (stamp[:8], region, "s3", "aws4_request"):
        key = sign(key, part)
    signature = hmac.new(key, to_sign.encode(), hashlib.sha256).hexdigest()
    return f"AWS4-HMAC-SHA256 Credential={key_id}/{scope}, SignedHeaders={names}, Signature={signature}"


class Bucket:
    def __init__(self, endpoint: str, name: str, region: str) -> None:
        self._endpoint, self.name, self._region = endpoint.rstrip("/"), name, region
        try:
            self._key_id, self._secret = os.environ["AWS_ACCESS_KEY_ID"], os.environ["AWS_SECRET_ACCESS_KEY"]
        except KeyError as err:
            raise BackupError(f"set {err.args[0]} to an R2 key that can use both buckets") from err

    def _call(self, method: str, key: str = "", query: dict[str, str] | None = None, copy_from: str = "") -> bytes:
        for attempt in range(TRIES):
            try:
                return self._send(method, key, query, copy_from)
            except urllib.error.HTTPError as err:
                if err.code not in BUSY or attempt == TRIES - 1:
                    code = re.search(r"<Code>(\w+)</Code>", err.read().decode(errors="replace"))
                    reason = code.group(1) if code else str(err.code)
                    raise BackupError(f"{method} {self.name}/{key} was refused: {reason}") from err
            except OSError as err:
                # A copy may have arrived even though the answer didn't. The bucket lock would then refuse a second one.
                if method != "GET" or attempt == TRIES - 1:
                    raise BackupError(f"couldn't reach {urllib.parse.urlsplit(self._endpoint).netloc}: {err}") from err
            time.sleep(2**attempt)
        raise AssertionError("the last try returns or raises")

    def _send(self, method: str, key: str, query: dict[str, str] | None, copy_from: str) -> bytes:
        url = urllib.parse.urlsplit(self._endpoint)
        path = urllib.parse.quote(f"/{self.name}/{key}" if key else f"/{self.name}")
        text = "&".join(f"{k}={urllib.parse.quote(v, safe='')}" for k, v in sorted((query or {}).items()))
        headers = {
            "host": url.netloc,
            "x-amz-content-sha256": EMPTY,
            "x-amz-date": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        }
        if copy_from:
            headers["x-amz-copy-source"] = urllib.parse.quote(copy_from)
        if token := os.environ.get("AWS_SESSION_TOKEN"):
            headers["x-amz-security-token"] = token
        headers["authorization"] = authorization(method, path, text, headers, self._key_id, self._secret, self._region)
        request = urllib.request.Request(  # noqa: S310 - the address comes from backend.hcl, which is in git
            f"{self._endpoint}{path}{'?' + text if text else ''}", method=method, headers=headers
        )
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:  # noqa: S310
            return bytes(response.read())

    def objects(self, prefix: str = "") -> dict[str, tuple[str, str]]:
        """List every key with its ETag, which identifies the contents, and its size."""
        found: dict[str, tuple[str, str]] = {}
        query = {"list-type": "2", "prefix": prefix}
        while True:
            page = ET.fromstring(self._call("GET", query=query))  # noqa: S314 - the reply comes from R2
            for item in page.iterfind("{*}Contents"):
                found[item.findtext("{*}Key", "")] = item.findtext("{*}ETag", ""), item.findtext("{*}Size", "")
            token = page.findtext("{*}NextContinuationToken")
            if not token:
                return found
            query["continuation-token"] = token

    def copy_to(self, other: Bucket, key: str, new_key: str) -> None:
        """Have R2 copy one object, then check that the copy is the same."""
        before = self.objects(key).get(key)
        reply = other._call("PUT", new_key, copy_from=f"/{self.name}/{key}")
        if b"<Error>" in reply:
            raise BackupError(f"R2 couldn't copy {key}")
        after, copy = self.objects(key).get(key), other.objects(new_key).get(new_key)
        if not before or not copy or before != after or copy[1] != before[1]:
            raise BackupError(f"{key} changed while it was being copied, so run this again")
        # Terraform uploads a state above 5 MB in parts. Its ETag then has a hyphen and depends on the parts, so the
        # copy can have another one.
        if copy[0] != before[0] and "-" not in before[0]:
            raise BackupError(f"the copy of {key} isn't the same as the original, so run this again")


def settings(account: Path) -> dict[str, str]:
    path = account / "backend.hcl"
    if not path.exists():
        raise BackupError(f"there is no {path}. Run first_run.py for this account first")
    text = path.read_text(encoding="utf-8")
    found = {}
    for name, pattern in (("bucket", r'^bucket\s*=\s*"([^"]+)"'), ("endpoint", r's3\s*=\s*"([^"]+)"')):
        match = re.search(pattern, text, re.M)
        if not match:
            raise BackupError(f"{path} doesn't set the {name}")
        found[name] = match.group(1)
    region = re.search(r'^region\s*=\s*"([^"]+)"', text, re.M)
    return {**found, "region": region.group(1) if region else "auto"}


def backup(state: Bucket, copies: Bucket) -> int:
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")
    keys = [key for key in state.objects() if key.endswith(STATE)]
    if not keys:
        if copies.objects():
            raise BackupError(
                f"{state.name} is empty, but {copies.name} has backups, so the state was lost. Don't apply anything. "
                "Use the list and restore commands first"
            )
        print(f"{state.name} is still empty, so there is nothing to back up")
        return 0
    for key in keys:
        state.copy_to(copies, key, f"{stamp}/{key}")
        print(f"copied {key}")
    print(f"{len(keys)} copied to {copies.name}/{stamp}/")
    return 0


def show(copies: Bucket, stack: str) -> int:
    keys = [key for key in copies.objects() if not stack or key.partition("/")[2] == f"{stack.strip('/')}/{STATE}"]
    print("\n".join(sorted(keys, reverse=True)) or "no backups")
    return 0


def restore(state: Bucket, copies: Bucket, wanted: str) -> int:
    _, _, key = wanted.partition("/")
    if wanted not in copies.objects(wanted):
        raise BackupError(f"{copies.name} has no {wanted}. Use the list command to see what there is")
    current = state.objects(key)
    if f"{key}.tflock" in current:
        raise BackupError(f"{key} is locked, so a run may still be using it. Wait for that run to end")
    if key in current:
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")
        state.copy_to(copies, key, f"{stamp}-before-restore/{key}")
        print(f"kept the current state as {stamp}-before-restore/{key}")
    copies.copy_to(state, wanted, key)
    print(f"restored {key}. Now run: stack.py plan {key.removesuffix('/' + STATE)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Back up and restore Terraform state in R2.")
    parser.add_argument("action", choices=("backup", "list", "restore"))
    parser.add_argument("account", help="the folder that holds backend.hcl, such as accounts/production")
    parser.add_argument("--stack", default="", help="with list: only this stack")
    parser.add_argument("--backup", default="", help="with restore: the copy to put back, as list shows it")
    parser.add_argument("--to", default="", help="the backup bucket, if it isn't named <state bucket>-backup")
    args = parser.parse_args(argv)
    try:
        config = settings(ROOT / args.account)
        state = Bucket(config["endpoint"], config["bucket"], config["region"])
        copies = Bucket(config["endpoint"], args.to or f"{config['bucket']}-backup", config["region"])
        if args.action == "backup":
            return backup(state, copies)
        if args.action == "list":
            return show(copies, args.stack)
        if not args.backup:
            raise BackupError("name the copy to put back with --backup")
        return restore(state, copies, args.backup)
    except BackupError as err:
        print(f"Stopped: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
