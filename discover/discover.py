#!/usr/bin/env python3
"""Find what already exists in a Cloudflare account and write Terraform import blocks for it.

It only reads. It never changes anything in Cloudflare.

  discover.py find --account-id <id> [--zone example.com] [--only dns_record,ruleset]
  discover.py generate <folder>
  discover.py check <folder>

It reads CLOUDFLARE_API_TOKEN if you set it. If not, it uses the login of the cf command.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import shutil
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

log = logging.getLogger("discover")

HERE = Path(__file__).resolve().parent
API = os.environ.get("CLOUDFLARE_BASE_URL", "https://api.cloudflare.com/client/v4").rstrip("/")
WORKERS = 6
MAX_PAGES = 1000
TIMEOUT = 60
TRIES = 5
BUSY = {429, 500, 502, 503, 504}
FIELD = re.compile(r"\{([a-z0-9_.]+)\}", re.I)
LABEL_FIELDS = ("name", "hostname", "title", "description", "id")

# Cloudflare says "you don't have this product" and "nothing is set up yet" in many ways. Anything that matches
# neither list is a real gap, usually a missing token permission, and the report puts it first.
NOT_AVAILABLE = re.compile(
    r"entitle|plan (type|level)|not available for your plan|purchase|quota|has not been granted|not been enabled", re.I
)
NOT_SET_UP = re.compile(r"not found|could not find|has not been linked|HTTP 404", re.I)

TERRAFORM_TF = """terraform {
  required_version = ">= 1.11, < 2.0"

  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 5.30"
    }
  }
}
"""

VARIABLES_TF = """variable "{name}" {{
  description = "Cloudflare {kind} ID."
  type        = string

  validation {{
    condition     = can(regex("^[0-9a-f]{{32}}$", var.{name}))
    error_message = "{name} must be 32 lowercase hexadecimal characters."
  }}
}}
"""

PROVIDERS_TF = """# The API token comes from the CLOUDFLARE_API_TOKEN environment variable. Never write it here.
provider "cloudflare" {}
"""

Obj = dict[str, Any]


class ApiError(Exception):
    """Cloudflare refused a request, or the request never got there."""


def reason_kind(message: str) -> str:
    """Sort a refusal into: not on the plan, nothing set up, or a gap someone must look at."""
    if NOT_AVAILABLE.search(message):
        return "unavailable"
    return "absent" if NOT_SET_UP.search(message) else "gap"


@dataclass(frozen=True)
class Page:
    result: Any
    info: Obj


class Client(Protocol):
    def get(self, path: str, params: dict[str, str]) -> Page: ...


class TokenClient:
    """Calls the API with the same token Terraform uses."""

    def __init__(self, token: str) -> None:
        self._token = token

    def get(self, path: str, params: dict[str, str]) -> Page:
        # R2 takes a jurisdiction as a header. Everything else goes in the address.
        extra = {k: v for k, v in params.items() if k.startswith("cf-")}
        rest = {k: v for k, v in params.items() if k not in extra}
        query = f"?{urllib.parse.urlencode(rest)}" if rest else ""
        request = urllib.request.Request(  # noqa: S310 - the address always starts with API
            f"{API}{path}{query}",
            headers={"Authorization": f"Bearer {self._token}", "User-Agent": "cloudflare-terraform-discover", **extra},
        )
        for attempt in range(TRIES):
            pause = str(2**attempt)
            try:
                with urllib.request.urlopen(request, timeout=TIMEOUT) as response:  # noqa: S310
                    body = json.load(response)
                return Page(body.get("result"), body.get("result_info") or {})
            except urllib.error.HTTPError as err:
                if err.code not in BUSY or attempt == TRIES - 1:
                    raise ApiError(describe_error(err.code, err.read())) from err
                pause = err.headers.get("Retry-After") or pause
            except ValueError as err:
                raise ApiError(f"Cloudflare returned something that isn't JSON: {err}") from err
            except OSError as err:
                if attempt == TRIES - 1:
                    raise ApiError(f"the request failed: {err}") from err
            # Retry-After can also be a date.
            time.sleep(int(pause) if pause.isdigit() else 2**attempt)
        raise AssertionError("the last try returns or raises")


def describe_error(code: int, body: bytes) -> str:
    try:
        errors = json.loads(body).get("errors") or []
        detail = "; ".join(str(e.get("message", "")) for e in errors)
    except (ValueError, AttributeError):
        detail = ""
    if code in {401, 403}:
        return f"the token can't read this ({detail or code})"
    return f"HTTP {code}: {detail}" if detail else f"HTTP {code}"


def program(name: str) -> str:
    """Find a program. On Windows, one that npm installed is a script, and only its full name starts it."""
    return shutil.which(name) or name


class CfClient:
    """Runs the cf command, so `cf auth login` is enough and no token is needed."""

    # cf uses its own path for this list.
    ALIASES = {"/accounts/{}/cfd_tunnel": "/accounts/{}/tunnels"}  # noqa: RUF012 - never changed

    def __init__(self) -> None:
        self._commands: dict[str, tuple[list[str], str]] = {}
        for command in json.loads(self._run(["cf", "schema", "--list"], {}).stdout):
            if command["httpMethod"] == "GET":
                path = command["apiPath"]
                self._commands.setdefault(path_shape(path), (command["command"].split(), path))

    @staticmethod
    def _run(argv: list[str], extra_env: dict[str, str]) -> subprocess.CompletedProcess[str]:
        try:
            return subprocess.run(  # noqa: S603 - arguments are a list, and no shell runs
                [program(argv[0]), *argv[1:]],
                check=True, capture_output=True, encoding="utf-8", timeout=TIMEOUT, env={**os.environ, **extra_env},
            )  # fmt: skip
        except subprocess.CalledProcessError as err:
            lines = [line.strip("│┌└ \t") for line in err.stderr.splitlines()]
            detail = " ".join(line for line in lines if line and line != "Error")
            raise ApiError(detail[:300] or f"cf exited with {err.returncode}") from err
        except (OSError, subprocess.TimeoutExpired) as err:
            raise ApiError(f"cf didn't run: {err}") from err

    def get(self, path: str, params: dict[str, str]) -> Page:
        words, values, env = self.command(path)
        options = [text for name, value in params.items() for text in (f"--{name.replace('_', '-')}", value)]
        try:
            done = self._run([*words, *values.values(), *options], env)
        except ApiError as err:
            # Most commands take a value from the path by position. A few want it as a flag, and say so.
            if not values or "Missing required argument" not in str(err):
                raise
            flags = [text for name, value in values.items() for text in (f"--{name.replace('_', '-')}", value)]
            done = self._run([*words, *flags, *options], env)
        try:
            result = json.loads(done.stdout) if done.stdout.strip() else None
            info = re.search(r"^result_info: (\{.*\})$", done.stderr, re.M)
            return Page(result, json.loads(info.group(1)) if info else {})
        except ValueError as err:
            raise ApiError("cf returned something that isn't JSON") from err

    def command(self, path: str) -> tuple[list[str], dict[str, str], dict[str, str]]:
        """Turn an API path into a cf command, the values it needs, and its environment.

        cf takes the zone and account separately from other values.
        """
        if path in self._commands:
            return self._commands[path][0], {}, {}
        _, scope, scope_id, *rest = path.split("/")
        shared = self.ALIASES.get("/".join(["", scope, "{}", *rest]))
        rest = shared.split("/")[3:] if shared else rest
        shapes = ["/".join(["", scope, "{}", *rest]), "/".join(["", "{}", "{}", *rest])]
        fits = [
            (known, match) for known in self._commands for s in shapes if (match := match_path(known, s)) is not None
        ]
        if not fits:
            raise ApiError("cf has no command for this. Set CLOUDFLARE_API_TOKEN and run it again")
        # /images/variants also fits /images/{image_id}, so take the path with the fewest gaps.
        known, match = min(fits, key=lambda fit: fit[0].count("{}"))
        words, template = self._commands[known]
        values = {n: v for n, v in zip(FIELD.findall(template), match) if n not in SCOPE_FIELDS}
        if scope == "zones":
            return [*words, "--zone", scope_id], values, {}
        return words, values, {"CLOUDFLARE_ACCOUNT_ID": scope_id}


SCOPE_FIELDS = {"account_id", "zone_id", "account_or_zone", "account_or_zone_id", "accounts_or_zones"}


def path_shape(path: str) -> str:
    return FIELD.sub("{}", path)


def match_path(shape: str, path: str) -> list[str] | None:
    """Return the values that fill the gaps in shape, or None if the path doesn't fit."""
    wanted, given = shape.split("/"), path.split("/")
    if len(wanted) != len(given):
        return None
    values = []
    for want, have in zip(wanted, given):
        if want == "{}":
            values.append(have)
        elif want != have:
            return None
    return values


def last_page(info: Obj) -> int:
    """Work out how many pages a list has. Many lists give only a total, and no number of pages."""
    if pages := int(info.get("total_pages") or 0):
        return pages
    total, size = int(info.get("total_count") or 0), int(info.get("per_page") or 0)
    return -(-total // size) if size else 1


def fetch_all(client: Client, path: str, key: str | None = None, first: dict[str, str] | None = None) -> list[Any]:
    """Read every page of a list."""
    items: list[Any] = []
    params = dict(first or {})
    for _ in range(MAX_PAGES):
        page = client.get(path, params)
        result = page.result
        if key and isinstance(result, dict):
            result = result.get(key)
        if isinstance(result, dict):
            # Some lists come back as an object keyed by ID.
            result = [{"id": k, **v} if isinstance(v, dict) else {"id": k} for k, v in result.items()]
        batch = result or []
        items += batch
        info = page.info
        cursor = info.get("cursor") or (info.get("cursors") or {}).get("after")
        number = int(info.get("page") or 1)
        if cursor and batch:
            params["cursor"] = str(cursor)
        elif batch and "cursor" not in params and number < last_page(info):
            if number < int(params.get("page", 1)):
                raise ApiError(f"asked for page {params['page']} and got page {number}, so part of the list is missing")
            params["page"] = str(number + 1)
        else:
            return items
    raise ApiError(f"stopped after {MAX_PAGES} pages")


def lookup(obj: Any, dotted: str) -> Any:
    for part in dotted.split("."):
        if not isinstance(obj, dict):
            return None
        obj = obj.get(part)
    return obj


def fill(template: str, values: Obj) -> str | None:
    """Fill in a template, or return None if a value is missing."""
    missing = [name for name in FIELD.findall(template) if lookup(values, name) in (None, "")]
    if missing:
        return None
    return FIELD.sub(lambda m: str(lookup(values, m.group(1))), template)


def is_wanted(obj: Obj, spec: Obj, values: Obj) -> bool:
    """Leave out what Cloudflare owns and what is still at its default."""
    if obj.get("read_only") is True or lookup(obj, "meta.read_only") is True:
        return False
    for name, allowed in spec.get("keep", {}).items():
        if lookup(obj, name) not in [fill(a, values) or a for a in allowed]:
            return False
    for name, unwanted in spec.get("skip", {}).items():
        actual = lookup(obj, name)
        if unwanted == "*":
            if actual is not None:
                return False
        elif actual == unwanted or (unwanted == [] and not actual):
            return False
    return True


def label(text: str) -> str:
    """Make a Terraform name, such as www_example_com_a."""
    name = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:60].strip("_") or "unnamed"
    return name if name[0].isalpha() else f"r_{name}"


@dataclass(frozen=True)
class Scope:
    kind: str  # "accounts" or "zones"
    id: str
    name: str

    def values(self) -> Obj:
        singular = "account" if self.kind == "accounts" else "zone"
        return {f"{singular}_id": self.id, "scope": f"{self.kind}/{self.id}", "scope_type": singular}


@dataclass(frozen=True)
class Found:
    type: str
    name: str
    import_id: str
    secrets: tuple[str, ...] = ()
    settings: Obj = field(default_factory=dict)


@dataclass
class Report:
    found: list[Found] = field(default_factory=list)
    problems: dict[str, str] = field(default_factory=dict)
    skipped: int = 0


class Discovery:
    def __init__(self, client: Client, types: dict[str, Obj], state_buckets: set[str] | None = None) -> None:
        self._client = client
        self._types = types
        self._state_buckets = state_buckets or set()

    def types_for(self, scope: Scope, only: set[str], skip: set[str]) -> list[str]:
        return [
            name
            for name, spec in self._types.items()
            if spec["path"].startswith((f"/{scope.kind}/", "/{scope}/"))
            and (not only or name in only)
            and name not in skip
        ]

    def run(self, scope: Scope, only: set[str], skip: set[str]) -> Report:
        report = Report()
        names = self.types_for(scope, only, skip)
        needed = [self._types[n]["parent"] for n in names if "parent" in self._types[n]]
        parents = list(dict.fromkeys(needed))
        with ThreadPoolExecutor(WORKERS) as pool:
            roots = [n for n in dict.fromkeys([*parents, *names]) if "parent" not in self._types[n]]
            objects = dict(zip(roots, pool.map(lambda n: self._read(n, scope, None), roots)))
            children = [(n, parent) for n in names if "parent" in self._types[n]
                        for parent in objects[self._types[n]["parent"]][0]]  # fmt: skip
            child_results = pool.map(lambda pair: self._read(pair[0], scope, pair[1]["_raw"]), children)
            results = [(n, objects[n]) for n in roots if n in names]
            results += [(n, r) for (n, _), r in zip(children, child_results)]
        self._collect(report, results)
        return report

    def _read(self, name: str, scope: Scope, parent: Obj | None) -> tuple[list[Obj], int, str | None]:
        """Return what to import, how many objects were left out, and any problem."""
        spec = self._types[name]
        base = {**scope.values(), **({"parent": parent} if parent else {})}
        kept: list[Obj] = []
        left_out = 0
        problem = None
        for choice in spec.get("choices", [None]):
            values = {**base, "choice": choice} if choice else base
            path = fill(spec["path"], {k: quoted(v) for k, v in values.items()})
            if path is None:
                return kept, left_out, "the parent has no usable ID"
            try:
                objects = self._objects(spec, path, values)
            except ApiError as err:
                if choice not in spec.get("optional", []):
                    problem = str(err)
                continue
            for obj in objects:
                mine = name == "r2_bucket" and obj.get("name") in self._state_buckets
                if is_wanted(obj, spec, values) and not mine:
                    kept.append({**obj, **values, "_raw": {**obj, "choice": choice}})
                else:
                    left_out += 1
        return kept, left_out, problem

    def _objects(self, spec: Obj, path: str, values: Obj) -> list[Obj]:
        if spec.get("single") or (spec.get("whole") and "choices" not in spec):
            result = self._client.get(path, {}).result
            if not result:
                return []
            return [result if isinstance(result, dict) else {"items": result}]
        params = {name: fill(value, values) or "" for name, value in spec.get("params", {}).items()}
        found = fetch_all(self._client, path, spec.get("key"), params)
        return [o if isinstance(o, dict) else {"id": o} for o in found]

    def _collect(self, report: Report, results: list[tuple[str, tuple[list[Obj], int, str | None]]]) -> None:
        used: set[tuple[str, str]] = set()
        for name, (objects, left_out, problem) in results:
            report.skipped += left_out
            if problem:
                report.problems[name] = problem
            for obj in objects:
                spec = self._types[name]
                import_id = fill(spec["import"], obj)
                if import_id is None:
                    report.problems[name] = "Cloudflare didn't return the ID that the import needs"
                    continue
                unique = base = label(self._title(name, spec, obj))
                number = 2
                while (name, unique) in used:
                    unique, number = f"{base}_{number}", number + 1
                used.add((name, unique))
                write = spec.get("write", [])
                # The provider wants all of these or none.
                settings = {n: obj[n] for n in write} if all(obj.get(n) is not None for n in write) else {}
                report.found.append(Found(name, unique, import_id, tuple(spec.get("secrets", ())), settings))

    @staticmethod
    def _title(name: str, spec: Obj, obj: Obj) -> str:
        if spec.get("label") and (text := fill(spec["label"], obj)):
            return text
        if spec.get("single"):
            return "this"
        return next((str(obj[f]) for f in LABEL_FIELDS if obj.get(f)), name)


def quoted(value: Any) -> Any:
    """Escape a value for use in a path. The scope already holds a slash on purpose."""
    if isinstance(value, dict):
        return {k: quoted(v) for k, v in value.items()}
    return urllib.parse.quote(value, safe="/") if isinstance(value, str) else value


def hcl_string(text: str) -> str:
    escaped = json.dumps(text, ensure_ascii=False)
    return escaped.replace("${", "$${").replace("%{", "%%{")


def imports_tf(found: list[Found]) -> str:
    blocks = ["# Written by discover.py. Delete this file once the import has been applied."]
    for item in sorted(found, key=lambda f: (f.type, f.name)):
        note = (
            f"# Terraform needs {' and '.join(item.secrets)}, which Cloudflare never shows.\n" if item.secrets else ""
        )
        blocks.append(
            f"{note}import {{\n  to = cloudflare_{item.type}.{item.name}\n  id = {hcl_string(item.import_id)}\n}}"
        )
    return "\n\n".join(blocks) + "\n"


SETTINGS_FILE = ".discover.json"
REPORT_SECTIONS = {
    "gap": (
        "What it couldn't read",
        "Something may exist here that this run missed. Give the token read access to these products and run it again.",
    ),
    "unavailable": ("Not on your plan", "Cloudflare says this account or zone doesn't have these products."),
    "absent": ("Not set up", "Cloudflare has nothing stored for these."),
}


def add_settings(text: str, settings: dict[str, Obj]) -> str:
    """Write values that Terraform doesn't read back during an import, such as a secret's version number."""
    for address, values in settings.items():
        kind, _, name = address.partition(".")
        lines = "".join(f"  {n} = {json.dumps(v)}\n" for n, v in values.items())
        text = text.replace(f'resource "{kind}" "{name}" {{\n', f'resource "{kind}" "{name}" {{\n{lines}')
    return text


def report_md(scope: Scope, report: Report, catalogue: Obj) -> str:
    counts: dict[str, int] = {}
    for item in report.found:
        counts[item.type] = counts.get(item.type, 0) + 1
    lines = [f"# What discover.py found in {scope.name}", "", "| Resource type | Found |", "|---|---|"]
    lines += [f"| cloudflare_{name} | {count} |" for name, count in sorted(counts.items())]
    lines += [
        "",
        f"It left out {report.skipped} objects: ones that Cloudflare owns, ones still at their default, and the "
        "buckets that hold this project's state.",
        "",
    ]
    for kind, (title, intro) in REPORT_SECTIONS.items():
        rows = [(n, w) for n, w in sorted(report.problems.items()) if reason_kind(w) == kind]
        lines += [f"## {title}", "", intro if rows else "Nothing.", ""]
        if rows:
            lines += ["| Resource type | Why |", "|---|---|"]
            lines += [f"| cloudflare_{n} | {w.replace('|', '/')} |" for n, w in rows] + [""]
    lines += ["## What it never looks for", "", "| Resource type | Why |", "|---|---|"]
    lines += [f"| cloudflare_{name} | {why} |" for name, why in catalogue["by_hand"].items()]
    lines += [
        "",
        "Terraform can't import these types. Write them by hand, and the first apply takes over the current settings:",
        "",
        ", ".join(f"cloudflare_{name}" for name in catalogue["no_import"]) + ".",
        "",
    ]
    return "\n".join(lines)


def state_buckets() -> set[str]:
    """Name the buckets that hold this project's state. The state stack manages those, so no other stack should."""
    found: set[str] = set()
    for path in (HERE.parent / "accounts").glob("*/backend.hcl"):
        if bucket := re.search(r'^bucket\s*=\s*"([^"]+)"', path.read_text(encoding="utf-8"), re.M):
            found |= {bucket.group(1), f"{bucket.group(1)}-backup"}
    return found


def project_lock() -> Path | None:
    """Find the lock file of a stack, so that discovery uses the provider version the rest of the project does."""
    patterns = (
        "accounts/*/*/.terraform.lock.hcl",
        "accounts/*/*/*/.terraform.lock.hcl",
        "examples/zone/.terraform.lock.hcl",
    )
    return next((path for pattern in patterns for path in sorted(HERE.parent.glob(pattern))), None)


def next_step(folder: Path) -> str:
    """Say how to turn a discovered folder into a stack, in a project that has stacks."""
    accounts = HERE.parent / "accounts"
    if not accounts.is_dir():
        return ""
    names = sorted(p.name for p in accounts.iterdir() if p.is_dir())
    account = names[0] if len(names) == 1 else "<account>"
    place = "account" if folder.name == "account" else f"zones/{folder.name}"
    if place == "account" and (accounts / account / place).exists():
        # The multi-account template has a stack of that name, for members and alerts.
        place = "existing"
    return f"Next: python3 tools/stack.py new accounts/{account}/{place} --from {folder.as_posix()}"


def write_folder(folder: Path, scope: Scope, report: Report, catalogue: Obj) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    lock = project_lock()
    if lock and not (folder / ".terraform.lock.hcl").exists():
        shutil.copy2(lock, folder)
    kind = "account" if scope.kind == "accounts" else "zone"
    files = {
        "terraform.tf": TERRAFORM_TF,
        "providers.tf": PROVIDERS_TF,
        "variables.tf": VARIABLES_TF.format(name=f"{kind}_id", kind=kind),
        "terraform.tfvars": f'{kind}_id = "{scope.id}"\n',
    }
    for name, text in files.items():
        if not (folder / name).exists():
            (folder / name).write_text(text, encoding="utf-8")
    settings = {f"cloudflare_{f.type}.{f.name}": f.settings for f in report.found if f.settings}
    (folder / SETTINGS_FILE).write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    (folder / "imports.tf").write_text(imports_tf(report.found), encoding="utf-8")
    (folder / "REPORT.md").write_text(report_md(scope, report, catalogue), encoding="utf-8")


def find_zones(client: Client, account_id: str, wanted: list[str]) -> list[Scope]:
    zones = [
        Scope("zones", z["id"], z["name"])
        for z in fetch_all(client, "/zones")
        if lookup(z, "account.id") == account_id and (not wanted or z["name"] in wanted)
    ]
    absent = set(wanted) - {z.name for z in zones}
    if absent:
        raise ApiError(f"no such zone in this account: {', '.join(sorted(absent))}")
    return zones


def make_client() -> Client:
    if token := os.environ.get("CLOUDFLARE_API_TOKEN"):
        if ssl.OPENSSL_VERSION.startswith("OpenSSL") and ssl.OPENSSL_VERSION_INFO < (3, 5):
            log.info(
                "Note: this Python has %s, which has no post-quantum key exchange. Your settings travel to this "
                "machine with the classical kind. A Python with OpenSSL 3.5 or later uses the post-quantum one.",
                " ".join(ssl.OPENSSL_VERSION.split()[:2]),
            )
        return TokenClient(token)
    if shutil.which("cf"):
        log.info("CLOUDFLARE_API_TOKEN isn't set, so this uses your cf login.")
        return CfClient()
    raise ApiError("set CLOUDFLARE_API_TOKEN, or install cf and run: cf auth login")


def load_catalogue() -> Obj:
    catalogue: Obj = json.loads((HERE / "catalogue.json").read_text(encoding="utf-8"))
    return catalogue


def names(text: str) -> set[str]:
    return {n.strip().removeprefix("cloudflare_") for n in text.split(",") if n.strip()}


def command_find(args: argparse.Namespace) -> int:
    catalogue = load_catalogue()
    only, skip = names(args.only), names(args.skip)
    if unknown := (only | skip) - set(catalogue["types"]):
        raise ApiError(f"not in the catalogue: {', '.join(sorted(unknown))}")
    folders = [args.out / "account", args.out / "zones"]
    if not args.force and any(f.exists() for f in folders):
        raise ApiError(f"{args.out} already holds a discovery. Use another --out, or --force to write over it")
    client = make_client()
    scopes = [] if args.zones_only else [Scope("accounts", args.account_id, "the account")]
    if not args.account_only:
        scopes += find_zones(client, args.account_id, args.zone)
    discovery = Discovery(client, catalogue["types"], state_buckets())
    places = [
        (scope, args.out / ("account" if scope.kind == "accounts" else f"zones/{scope.name}")) for scope in scopes
    ]
    for _, folder in places:
        # A stack has backend.tf, and a discovery has the settings file. Only a discovery is safe to delete.
        is_ours = (folder / SETTINGS_FILE).exists() and not (folder / "backend.tf").exists()
        if folder.exists() and any(folder.iterdir()) and not is_ours:
            raise ApiError(f"{folder} wasn't written by this command, so nothing was changed. Use another --out")
    for scope, folder in places:
        report = discovery.run(scope, only, skip)
        if args.force and folder.exists():
            # Code from an earlier run wouldn't match the new imports.
            shutil.rmtree(folder)
        write_folder(folder, scope, report, catalogue)
        gaps = sum(1 for why in report.problems.values() if reason_kind(why) == "gap")
        print(f"{folder}: {len(report.found)} to import")
        if gaps:
            print(f"  {gaps} types it couldn't read, so something may be missing. See {folder / 'REPORT.md'}")
    print("Next, for each folder you want:")
    for _, folder in places:
        print(f"  python3 {Path(sys.argv[0]).as_posix()} generate {folder.as_posix()}")
    return 0


def terraform(folder: Path, *words: str, may_fail: bool = False) -> str:
    try:
        done = subprocess.run(  # noqa: S603 - arguments are a list, and no shell runs
            [program("terraform"), f"-chdir={folder}", *words],
            capture_output=True, encoding="utf-8", timeout=1800, check=False,
        )  # fmt: skip
    except (OSError, subprocess.TimeoutExpired) as err:
        raise ApiError(f"terraform didn't run: {err}") from err
    if done.returncode != 0 and not may_fail:
        raise ApiError(f"terraform {words[0]} failed:\n{done.stderr.strip()}")
    return done.stdout


# What the provider says when generated code can't be used as it is. Each one names the attribute to drop. The check at
# the end proves that dropping it changes nothing in Cloudflare.
DROP_HINTS = (re.compile(r'"([a-z0-9_]+)" can ?not be set if'),)
# Cloudflare returned part of a block, and the provider insists on the rest. Leave the block as Cloudflare has it.
IGNORE_HINTS = (
    re.compile(r"Must set a configuration value for the ([a-z0-9_]+)\.[a-z0-9_]+ attribute"),
    re.compile(r'Inappropriate value for attribute "([a-z0-9_]+)": attributes? .* (?:is|are) required'),
)
ONE_OF = re.compile(r"one of these attributes must be configured: \[([a-z0-9_,]+)\]", re.I)
RESOURCE = re.compile(r'^resource "cloudflare_(\w+)" "\w+" \{\n.*?^\}\n', re.M | re.S)
# Where only one of a pair may be set, keep this one.
PREFERRED = {"policies"}


def attribute_to_drop(detail: str) -> str | None:
    text = " ".join(detail.split())
    for hint in (*DROP_HINTS, *IGNORE_HINTS):
        if found := hint.search(text):
            return found.group(1)
    if (found := ONE_OF.search(text)) and (keep := PREFERRED & set(names := found.group(1).split(","))):
        return next((n for n in names if n not in keep), None)
    return None


def drop_nulls(text: str) -> str:
    """Remove `name = null`, which means the same as leaving it out, and any block that is then empty."""
    text = re.sub(
        r"^( *)(\w+) *= null # sensitive$", r"\1# \2 is secret, so Cloudflare doesn't return it.", text, flags=re.M
    )
    text = re.sub(r"^ *\w+ *= null\n", "", text, flags=re.M)
    while (shorter := re.sub(r"^ *\w+ *= \{\n *\}\n", "", text, flags=re.M)) != text:
        text = shorter
    return text


def drop_attribute(text: str, address: str, name: str) -> str:
    """Remove one top-level attribute from one resource. Terraform's generated layout makes this safe line by line."""
    kind, _, label_ = address.partition(".")
    lines = text.splitlines(keepends=True)
    try:
        start = lines.index(f'resource "{kind}" "{label_}" {{\n')
        end = lines.index("}\n", start)
    except ValueError:
        return text
    first = next((i for i in range(start, end) if re.match(rf"  {name} *= ", lines[i])), None)
    if first is None:
        return text
    last = first
    if lines[first].rstrip().endswith(("{", "[")):
        last = next(i for i in range(first + 1, end) if re.match(r"  [}\]]", lines[i]))
    return "".join(lines[:first] + lines[last + 1 :])


def ignore_attribute(text: str, address: str, name: str) -> str:
    kind, _, label_ = address.partition(".")
    lines = text.splitlines(keepends=True)
    end = lines.index("}\n", lines.index(f'resource "{kind}" "{label_}" {{\n'))
    note = [
        "\n  lifecycle {\n",
        "    # Cloudflare holds part of this block, and the provider needs all of it. Remove this to set it here.\n",
        f"    ignore_changes = [{name}]\n",
        "  }\n",
    ]
    return "".join([*lines[:end], *note, *lines[end:]])


def address_at(text: str, line: int) -> str:
    """Name the resource that a line of generated code belongs to."""
    starts = re.findall(r'^resource "(\w+)" "(\w+)" \{$', "\n".join(text.splitlines()[:line]), re.M)
    return ".".join(starts[-1]) if starts else ""


def fix_generated(folder: Path) -> list[str]:
    """Drop what the provider refuses, and return a note for each fix."""
    path = folder / "generated.tf"
    notes: list[str] = []
    for _ in range(10):
        found = json.loads(terraform(folder, "validate", "-json", may_fail=True)).get("diagnostics", [])
        text = before = path.read_text(encoding="utf-8")
        for problem in found:
            line = problem.get("range", {}).get("start", {}).get("line", 0)
            address, detail = problem.get("address") or address_at(before, line), problem.get("detail", "")
            name = attribute_to_drop(detail)
            if problem.get("severity") == "error" and name and (shorter := drop_attribute(text, address, name)) != text:
                if any(hint.search(" ".join(detail.split())) for hint in IGNORE_HINTS):
                    shorter = ignore_attribute(shorter, address, name)
                text = shorter
                notes.append(f"left out {name} in {address}: {' '.join(detail.split()).split('. ')[0]}")
        if text == before:
            return notes
        path.write_text(text, encoding="utf-8")
    return notes


IMPORT = re.compile(
    r"(?:^# Terraform needs[^\n]*\n)?^import \{\n  to = (cloudflare_\w+\.\w+)\n  id = [^\n]*\n\}\n\n?", re.M
)


def drop_unread(folder: Path) -> list[str]:
    """Take out each import that Terraform wrote no code for, because it couldn't read the object."""
    made = set(
        re.findall(r'^resource "(\w+)" "(\w+)" \{$', (folder / "generated.tf").read_text(encoding="utf-8"), re.M)
    )
    path = folder / "imports.tf"
    text = path.read_text(encoding="utf-8")
    unread = [m.group(1) for m in IMPORT.finditer(text) if tuple(m.group(1).split(".")) not in made]
    if unread:
        kept = IMPORT.sub(lambda m: "" if m.group(1) in unread else m.group(0), text)
        path.write_text(kept.rstrip("\n") + "\n", encoding="utf-8")
        lines = ["", "## What Terraform couldn't read", ""]
        lines += [
            "These exist, but they aren't in the code. Check that the token can read them, or look in the dashboard.",
            "",
        ]
        lines += [f"- `{address}`" for address in unread]
        with (folder / "REPORT.md").open("a", encoding="utf-8") as report:
            report.write("\n".join(lines) + "\n")
    return unread


def split_by_type(folder: Path) -> list[str]:
    """Move the generated resources into one file for each type, so they are easier to review."""
    path = folder / "generated.tf"
    files: dict[str, list[str]] = {}
    for block in RESOURCE.finditer(path.read_text(encoding="utf-8")):
        files.setdefault(block.group(1), []).append(block.group(0))
    for name, resources in files.items():
        (folder / f"{name}.tf").write_text("\n".join(resources), encoding="utf-8")
    path.unlink()
    return sorted(files)


def command_generate(args: argparse.Namespace) -> int:
    folder: Path = args.folder
    if not (folder / "imports.tf").exists():
        raise ApiError(f"{folder} has no imports.tf. Run the find command first")
    if already := [f.name for f in folder.glob("*.tf") if "\nresource " in "\n" + f.read_text(encoding="utf-8")]:
        raise ApiError(
            f"{folder} already has resources in {', '.join(sorted(already))}, so nothing was generated. To check that "
            "code, use the check command. To start again, run find with --force"
        )
    terraform(folder, "init", "-input=false")
    # The plan reports errors in code it has just written, and the next step fixes the ones it can.
    terraform(folder, "plan", "-input=false", "-generate-config-out=generated.tf", may_fail=True)
    path = folder / "generated.tf"
    if not path.exists():
        terraform(folder, "plan", "-input=false")
        raise ApiError("terraform generated nothing")
    notes = [f"left out {address}: Terraform couldn't read it. See REPORT.md" for address in drop_unread(folder)]
    notes += fix_generated(folder)
    text = drop_nulls(path.read_text(encoding="utf-8"))
    known = (folder / "terraform.tfvars").read_text(encoding="utf-8")
    for name, value in re.findall(r'^(\w+) = "(\w+)"$', known, re.M):
        text = re.sub(rf'^(  {name} *= )"{value}"$', rf"\1var.{name}", text, flags=re.M)
    path.write_text(text, encoding="utf-8")
    notes += fix_generated(folder)
    settings = json.loads((folder / SETTINGS_FILE).read_text(encoding="utf-8"))
    path.write_text(add_settings(path.read_text(encoding="utf-8"), settings), encoding="utf-8")
    for note in notes:
        print(note)
    print(f"Wrote {', '.join(f'{name}.tf' for name in split_by_type(folder))}")
    terraform(folder, "fmt")
    return command_check(args)


def show(value: Any, hidden: Any) -> str:
    if hidden:
        return "(secret)"
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= 70 else f"{text[:67]}..."


@dataclass
class Changes:
    imports: int = 0
    harmless: list[str] = field(default_factory=list)
    others: list[str] = field(default_factory=list)


def plan_changes(plan: Obj, catalogue: Obj) -> Changes:
    """Count the imports in a plan, and describe everything that isn't a clean import."""
    found = Changes()
    for change in plan.get("resource_changes", []):
        detail, kind = change["change"], change["type"].removeprefix("cloudflare_")
        found.imports += bool(detail.get("importing"))
        if detail["actions"] in (["no-op"], ["read"]):
            continue
        lines, changed = [f"{'/'.join(detail['actions'])} {change['address']}"], set()
        before, after = detail["before"] or {}, detail["after"] or {}
        unknown, secret = detail.get("after_unknown") or {}, detail.get("after_sensitive") or {}
        for name in sorted({*before, *after}) if detail["actions"] == ["update"] else []:
            if unknown.get(name) is not True and before.get(name) != after.get(name):
                changed.add(name)
                hidden = secret.get(name) if isinstance(secret, dict) else secret
                lines.append(f"  {name}: {show(before.get(name), hidden)} -> {show(after.get(name), hidden)}")
        known = catalogue["harmless_updates"].get(kind)
        if known and changed and changed <= set(known["attributes"]):
            found.harmless += [*lines, f"  harmless: {known['why']}"]
            continue
        found.others += lines
        if detail["actions"] == ["update"] and (secrets := catalogue["types"].get(kind, {}).get("secrets")):
            found.others.append(
                f"  careful: Terraform doesn't know {' or '.join(secrets)}, and this update may clear it"
            )
    return found


def command_check(args: argparse.Namespace) -> int:
    plan_file = ".discover.tfplan"
    try:
        terraform(args.folder, "plan", "-input=false", "-no-color", f"-out={plan_file}")
        plan = json.loads(terraform(args.folder, "show", "-json", plan_file))
    finally:
        (args.folder / plan_file).unlink(missing_ok=True)
    changes = plan_changes(plan, load_catalogue())
    for title, lines in (("Harmless", changes.harmless), ("Needs a decision", changes.others)):
        if lines:
            print("\n".join([f"{title}:", *(f"  {line}" for line in lines)]))
    count = sum(1 for line in changes.others if not line.startswith(" "))
    print(f"{changes.imports} to import, {count} that would change something")
    if count:
        print("Don't apply yet. Edit the code until it matches what exists, then run the check command again.")
        print("If one can't be made to match, delete its resource block and its import block. It stays as it is.")
        return 1
    if changes.harmless:
        print(
            "Safe to apply. A plan will show the harmless updates as changes. They send Cloudflare what it already has."
        )
    else:
        print("Safe to apply: it only records what exists, and changes nothing in Cloudflare.")
    if step := next_step(args.folder):
        print(step)
    return 0


def account_id(text: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{32}", text):
        raise argparse.ArgumentTypeError("an account ID is 32 lowercase hexadecimal characters")
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bring an existing Cloudflare account under Terraform. Only reads.")
    commands = parser.add_subparsers(dest="command", required=True)
    find = commands.add_parser("find", help="write import blocks for what exists")
    find.add_argument("--account-id", required=True, type=account_id)
    find.add_argument("--zone", action="append", default=[], help="only this zone; repeat for more")
    find.add_argument("--account-only", action="store_true", help="leave out the zones")
    find.add_argument("--zones-only", action="store_true", help="leave out the account")
    find.add_argument("--only", default="", help="resource types to look for, separated by commas")
    find.add_argument("--skip", default="", help="resource types to leave out, separated by commas")
    find.add_argument("--out", type=Path, default=Path("discovered"), help="folder to write to")
    find.add_argument("--force", action="store_true", help="start again, and delete what an earlier run wrote")
    find.set_defaults(run=command_find)
    generate = commands.add_parser("generate", help="write the Terraform code for what was found, and check it")
    generate.add_argument("folder", type=Path)
    generate.set_defaults(run=command_generate)
    check = commands.add_parser("check", help="confirm a plan only imports and changes nothing")
    check.add_argument("folder", type=Path)
    check.set_defaults(run=command_check)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        return int(args.run(args))
    except ApiError as err:
        log.error("Stopped: %s", err)
        return 1


if __name__ == "__main__":
    sys.exit(main())
