#!/usr/bin/env python3
"""Write the resource tables in the documents, and check that every Cloudflare resource type is covered.

  write_tables.py           update the tables
  write_tables.py --check   change nothing, and fail if a table is out of date or a type is missing

The facts are in docs/data/: resources.json (permission and import ID, from the provider's documentation and
Cloudflare's API schema), not-covered.json (why a type has no example), applied.json (tried in a real account) and
kept-on-destroy.json (a destroy changes nothing). discover/catalogue.json says what can be imported."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- table: start -->", "<!-- table: end -->"
RESOURCE = re.compile(r'^resource "cloudflare_(\w+)" "\w+" \{\n(.*?)^\}', re.M | re.S)
PHASE = re.compile(r'^\s*phase\s*=\s*"(\w+)"', re.M)
# A ruleset needs the permission of the product whose phase it belongs to.
PHASES = {
    "ddos_l4": "L4 DDoS Managed Ruleset Write",
    "ddos_l7": "HTTP DDoS Managed Ruleset Write",
    "http_config_settings": "Config Settings Write",
    "http_custom_errors": "Custom Errors Write",
    "http_log_custom_fields": "Logs Write",
    "http_ratelimit": "Zone WAF Write",
    "http_request_cache_settings": "Cache Settings Write",
    "http_request_dynamic_redirect": "Dynamic URL Redirects Write",
    "http_request_firewall_custom": "Zone WAF Write",
    "http_request_firewall_managed": "Zone WAF Write",
    "http_request_late_transform": "Zone Transform Rules Write",
    "http_request_origin": "Origin Write",
    "http_request_redirect": "Mass URL Redirects Write",
    "http_request_transform": "Zone Transform Rules Write",
    "http_response_compression": "Response Compression Write",
    "http_response_headers_transform": "Zone Transform Rules Write",
    "magic_transit": "Magic Firewall Write",
}
EITHER = "<{accounts|zones}/{account_id|zone_id}>"
NO_IMPORT = "Can't be imported"
ACCOUNT_WAF = {"http_ratelimit", "http_request_firewall_custom", "http_request_firewall_managed", "ddos_l7"}


def read_json(path: Path) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data


def used_in(folder: Path) -> list[tuple[str, str, str]]:
    """List each resource type in a folder, with a ruleset's phase, and whether it's for an account or a zone."""
    found = set()
    for path in folder.glob("*.tf"):
        for kind, body in RESOURCE.findall(path.read_text(encoding="utf-8")):
            phase = PHASE.search(body) if kind == "ruleset" else None
            scope = "account" if re.search(r"^  account_id\s*=", body, re.M) else "zone"
            found.add((kind, phase.group(1) if phase else "", scope))
    return sorted(found)


def example_table(folder: Path, facts: dict[str, Any]) -> str:
    rows = ["| Resource | Token permission | Import ID |", "|---|---|---|"]
    for kind, phase, scope in used_in(folder):
        name, needs = f"`cloudflare_{kind}`", facts[kind]["permission"] or "Not documented"
        if phase:
            name += f", `{phase}`"
            needs = "Account WAF Write" if scope == "account" and phase in ACCOUNT_WAF else PHASES[phase]
        import_id = (facts[kind]["import"] or "").replace(EITHER, f"{scope}s/<{scope}_id>")
        rows.append(f"| {name} | {needs} | {f'`{import_id}`' if import_id else NO_IMPORT} |")
    return "\n".join(dict.fromkeys(rows))


def coverage(facts: dict[str, Any], not_covered: dict[str, str]) -> tuple[str, list[str]]:
    """List every resource type with where it is used, and name what has neither an example nor a reason."""
    where: dict[str, list[str]] = {}
    for folder in sorted((ROOT / "examples").iterdir()):
        for kind in {k for k, _, _ in used_in(folder)} if folder.is_dir() else ():
            where.setdefault(kind, []).append(folder.name)
    problems = [f"cloudflare_{k} has no example and no reason in docs/data/not-covered.json" for k in facts
                if k not in where and k not in not_covered]  # fmt: skip
    problems += [f"cloudflare_{k} has an example, so take it out of docs/data/not-covered.json" for k in not_covered
                 if k in where]  # fmt: skip
    problems += [f"cloudflare_{k} isn't in docs/data/resources.json" for k in where if k not in facts]
    catalogue = read_json(ROOT / "discover" / "catalogue.json")
    applied = set(read_json(ROOT / "docs" / "data" / "applied.json"))
    extra = sorted(applied - set(where))
    problems += [f"docs/data/applied.json has cloudflare_{k}, which has no example" for k in extra]
    kept = set(read_json(ROOT / "docs" / "data" / "kept-on-destroy.json"))
    unknown = sorted(kept - set(facts))
    problems += [f"docs/data/kept-on-destroy.json has an unknown type, cloudflare_{k}" for k in unknown]
    said = f"{len(applied)} of the {len(where)} resource types"
    if said not in (ROOT / "README.md").read_text(encoding="utf-8"):
        problems.append(f'README.md should say "{said}" under "What has been tested"')
    rows = [
        "| Resource | Example | Applied for real | After a destroy | Can discovery find it? |",
        "|---|---|---|---|---|",
    ]
    for kind in facts:
        places = ", ".join(f"[{n}](../examples/{n}/README.md)" for n in where.get(kind, []))
        if kind in catalogue["types"]:
            found = "Yes"
        elif kind in catalogue["no_import"]:
            found = "No: Terraform can't import it"
        else:
            found = f"No: {catalogue['by_hand'].get(kind, 'not in the catalogue')}"
        tried = "Yes" if kind in applied else ""
        after = "Stays as it was" if kind in kept else ""
        example = places or not_covered.get(kind, "Missing")
        rows.append(f"| `cloudflare_{kind}` | {example} | {tried} | {after} | {found} |")
    count = f"{len(where)} of the provider's {len(facts)} resource types have an example. "
    count += f"{len(applied)} of them have been created and deleted in a real account."
    return "\n".join([count, "", *rows]), problems


def put_table(path: Path, table: str, check: bool) -> str | None:
    """Replace the table in a document. Return a problem if it can't, or if it should have been done already."""
    name = path.relative_to(ROOT).as_posix()
    if not path.exists():
        return f"{name} is missing"
    text = path.read_text(encoding="utf-8")
    if text.count(START) != 1 or text.count(END) != 1:
        return f"{name} needs one {START} and one {END}"
    before, _, rest = text.partition(START)
    new = f"{before}{START}\n{table}\n{END}{rest.partition(END)[2]}"
    if new == text:
        return None
    if check:
        return f"{name} is out of date, so run tools/write_tables.py"
    path.write_text(new, encoding="utf-8")
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Update the resource tables, and check that every type is covered.")
    parser.add_argument("--check", action="store_true", help="change nothing, and fail if something is out of date")
    args = parser.parse_args(argv)
    facts = read_json(ROOT / "docs" / "data" / "resources.json")
    table, problems = coverage(facts, read_json(ROOT / "docs" / "data" / "not-covered.json"))
    folders = sorted(p for p in (ROOT / "examples").iterdir() if p.is_dir())
    results = [put_table(folder / "README.md", example_table(folder, facts), args.check) for folder in folders]
    results.append(put_table(ROOT / "docs" / "coverage.md", table, args.check))
    index = (ROOT / "examples" / "README.md").read_text(encoding="utf-8")
    problems += [
        f"examples/README.md doesn't link to {f.name}" for f in folders if f"({f.name}/README.md)" not in index
    ]
    problems += [r for r in results if r]
    print("\n".join(problems) or f"{len(folders)} examples and {len(facts)} resource types are covered.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
