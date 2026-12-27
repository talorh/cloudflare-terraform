#!/usr/bin/env python3
"""Read a Terraform plan and say what it removes, what it weakens, and whether someone approved that.

  terraform show -json plan.tfplan | plan_check.py --approvals approvals.txt

A plan that removes or weakens something needs a line in approvals.txt, next to the code, with a reason:

  remove cloudflare_dns_record.old_app       # CHG0012345: the service was retired

The rules are listed in RULES. stack.py runs this before every apply.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

Obj = dict[str, Any]

RULES = {
    "remove": "deletes something",
    "replace": "deletes something and makes it again",
    "forget": "stops managing something and leaves it in Cloudflare",
    "remove-rule": "deletes or turns off a rule, or stops it blocking. That includes managed rules set to log",
    "weak-tls": "allows unencrypted or outdated connections",
    "no-post-quantum": "turns post-quantum key exchange off, or stops asking for it",
    "no-dnssec": "turns DNSSEC off",
    "no-2fa": "lets members sign in without two-factor authentication",
    "public-access": "lets anyone through Access",
    "public-bucket": "opens an R2 bucket on its r2.dev address",
    "shorter-lock": "lets files in a locked R2 bucket be changed or deleted sooner",
    "skip-everything": "skips security rules for all traffic",
    "endless-token": "makes an API token that never expires",
}
STOPS = ("block", "managed_challenge", "challenge", "js_challenge")
DEVICE_PROFILES = ("zero_trust_device_default_profile", "zero_trust_device_custom_profile")


class PlanError(Exception):
    """The plan or the approvals can't be used."""


@dataclass(frozen=True)
class Finding:
    rule: str
    target: str

    def __str__(self) -> str:
        return f"{self.rule} {self.target}"


@dataclass
class Result:
    counts: dict[str, int] = field(default_factory=lambda: dict.fromkeys(("import", "add", "change", "destroy"), 0))
    lines: dict[str, list[str]] = field(default_factory=dict)
    findings: list[Finding] = field(default_factory=list)
    approved: dict[Finding, str] = field(default_factory=dict)
    fingerprint: str = ""

    @property
    def missing(self) -> list[Finding]:
        return [f for f in self.findings if f not in self.approved]

    @property
    def is_empty(self) -> bool:
        return not any(self.counts.values()) and not self.lines


def read_approvals(path: Path) -> dict[Finding, str]:
    """Read approvals.txt. Every line needs a known rule, an address and a reason."""
    approvals: dict[Finding, str] = {}
    if not path.exists():
        return approvals
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        # The line that summary() asks for has two spaces here. A name can hold " #" itself.
        entry, _, reason = line.partition("  #" if "  #" in line.strip() else " #")
        words = entry.split(maxsplit=1)
        if len(words) != 2 or words[0] not in RULES or not reason.strip():
            raise PlanError(f"{path}:{number}: write it as: <rule> <address>  # <reason>. Rules: {', '.join(RULES)}")
        approvals[Finding(words[0], words[1].strip())] = reason.strip()
    return approvals


def rule_key(rule: Obj) -> str:
    """Name a rule by the first of these that it has, on one line, so that it fits in approvals.txt."""
    name = rule.get("ref") or rule.get("description") or rule.get("expression") or rule.get("id")
    return " ".join(str(name).split())


def overrides(rule: Obj) -> Obj:
    """What a rule changes in the managed ruleset it runs."""
    found: Obj = (rule.get("action_parameters") or {}).get("overrides") or {}
    return found


def is_quiet(override: Obj) -> bool:
    return override.get("enabled") is False or override.get("action") not in (None, *STOPS)


def is_softer(before: Obj, after: Obj) -> bool:
    """Say whether a rule was on and is now off, or used to stop traffic and now doesn't."""
    if before.get("enabled") is False:
        return False
    if after.get("enabled") is False or (before.get("action") in STOPS and after.get("action") not in STOPS):
        return True
    # Managed rules keep the action "execute". An override is what turns them off, or makes them only log.
    return is_quiet(overrides(after)) and not is_quiet(overrides(before))


def dropped_rules(before: Obj, after: Obj) -> Iterator[str]:
    """Name each ruleset rule that no longer does its job. Terraform shows this only as an update."""
    left = {rule_key(r): r for r in after.get("rules") or []}
    for rule in before.get("rules") or []:
        if is_softer(rule, left.get(rule_key(rule), {"enabled": False})):
            yield rule_key(rule)


def still_locks(before: Obj, after: Obj) -> bool:
    """Say whether a bucket lock rule covers at least the same files, for at least as long."""
    old, new = before.get("condition") or {}, after.get("condition") or {}
    if not str(before.get("prefix") or "").startswith(after.get("prefix") or ""):
        return False
    if new.get("type") == "Indefinite":
        return True
    limit = "date" if new.get("type") == "Date" else "max_age_seconds"
    return bool(new.get("type") == old.get("type") and old.get(limit) and new.get(limit) and new[limit] >= old[limit])


def loosens_a_lock(before: Obj, after: Obj) -> bool:
    old, new = ([r for r in lock.get("rules") or [] if r.get("enabled") is not False] for lock in (before, after))
    return any(not any(still_locks(was, now) for now in new) for was in old)


def is_everyone(rules: Any) -> bool:
    return any("everyone" in r and r["everyone"] is not None for r in rules or [])


def lets_anyone_in(policy: Obj) -> bool:
    """Say whether an Access policy opens an application to everyone.

    Service Auth, called non_identity, asks for no sign-in at all.
    """
    limits = [r for r in policy.get("require") or [] if not is_everyone([r])]
    return (
        policy.get("decision") in ("allow", "bypass", "non_identity")
        and is_everyone(policy.get("include"))
        and not limits
    )


def access_policies(kind: str, after: Obj) -> list[Obj]:
    """List the Access policies in a resource. An application can hold its own, or name ones made elsewhere."""
    if kind == "zero_trust_access_policy":
        return [after]
    return after.get("policies") or [] if kind == "zero_trust_access_application" else []


def weaknesses(kind: str, after: Obj) -> Iterator[str]:
    """Name each rule that these settings break."""
    setting, value = after.get("setting_id"), after.get("value")
    customer_tls = (after.get("ssl") or {}).get("settings") or {} if kind == "custom_hostname" else {}
    if kind == "zone_setting" and setting == "ssl" and value in ("off", "flexible"):
        yield "weak-tls"
    if kind in ("zone_setting", "hostname_tls_setting") and setting == "min_tls_version" and value in ("1.0", "1.1"):
        yield "weak-tls"
    if (after.get("min_tls") if kind == "r2_custom_domain" else customer_tls.get("min_tls_version")) in ("1.0", "1.1"):
        yield "weak-tls"
    if kind == "zone_setting" and setting == "always_use_https" and value == "off":
        yield "weak-tls"
    # Visitors get post-quantum key exchange only over TLS 1.3, and devices only over MASQUE.
    if kind == "zone_setting" and setting == "tls_1_3" and value == "off":
        yield "no-post-quantum"
    if customer_tls.get("tls_1_3") == "off":
        yield "no-post-quantum"
    if kind == "zone_auto_origin_tls_kex" and after.get("enabled") is False:
        yield "no-post-quantum"
    if kind in DEVICE_PROFILES and after.get("tunnel_protocol") == "wireguard":
        yield "no-post-quantum"
    if kind == "zone_dnssec" and after.get("status") == "disabled":
        yield "no-dnssec"
    if kind == "account" and (after.get("settings") or {}).get("enforce_twofactor") is False:
        yield "no-2fa"
    if any(lets_anyone_in(policy) for policy in access_policies(kind, after)):
        yield "public-access"
    if kind == "r2_managed_domain" and after.get("enabled") is True:
        yield "public-bucket"
    if kind in ("account_token", "api_token") and not after.get("expires_on"):
        yield "endless-token"
    if kind == "ruleset":
        rules = [r for r in after.get("rules") or [] if r.get("enabled") is not False]
        if any(r.get("action") == "skip" and str(r.get("expression")).strip("() ") == "true" for r in rules):
            yield "skip-everything"


def drops_post_quantum(before: Obj, after: Obj) -> bool:
    """Say whether the origin had to use post-quantum key exchange, and no longer does."""
    return "pqh" in (before.get("value") or []) and "pqh" not in (after.get("value") or [])


def without_secrets(value: Any, secret: Any) -> Any:
    """Blank out anything Terraform marks as sensitive."""
    if secret is True:
        return "(secret)"
    if isinstance(value, dict) and isinstance(secret, dict):
        return {k: without_secrets(v, secret.get(k)) for k, v in value.items()}
    if isinstance(value, list) and isinstance(secret, list):
        return [without_secrets(v, secret[i] if i < len(secret) else None) for i, v in enumerate(value)]
    return value


def essence(detail: Obj) -> Any:
    """Keep what a change does. Cloudflare updates counters and dates on its own, so unchanged values don't count."""
    before = without_secrets(detail.get("before"), detail.get("before_sensitive")) or {}
    after = without_secrets(detail.get("after"), detail.get("after_sensitive")) or {}
    if detail["actions"] == ["update"]:
        names = [n for n in sorted({*before, *after}) if before.get(n) != after.get(n)]
        return [[n, before.get(n), after.get(n)] for n in names]
    return [before.get("id"), after, detail.get("replace_paths")]


def fingerprint(plan: Obj) -> str:
    """Identify what a plan does. Two plans that do the same thing have the same fingerprint."""
    changes = []
    for change in plan.get("resource_changes", []):
        detail, moved_from = change["change"], change.get("previous_address")
        import_id = (detail.get("importing") or {}).get("id")
        if detail["actions"] in (["no-op"], ["read"]) and not import_id and not moved_from:
            continue
        what = [detail["actions"], essence(detail), detail.get("after_unknown")]
        changes.append([change["address"], change.get("deposed"), moved_from, import_id, what])
    outputs = {
        name: [o["actions"], without_secrets(o.get("after"), o.get("after_sensitive"))]
        for name, o in (plan.get("output_changes") or {}).items()
        if o["actions"] != ["no-op"]
    }
    text = json.dumps([sorted(changes, key=lambda c: str(c[:2])), outputs], sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()


def check(plan: Obj, approvals: dict[Finding, str]) -> Result:
    if plan.get("errored"):
        raise PlanError("the plan has errors, so it can't be checked")
    result = Result(fingerprint=fingerprint(plan))
    for change in plan.get("resource_changes", []):
        detail, address = change["change"], change["address"]
        kind = change["type"].removeprefix("cloudflare_")
        before, after, actions = detail.get("before") or {}, detail.get("after") or {}, set(detail["actions"])
        if detail.get("importing"):
            result.counts["import"] += 1
            result.lines.setdefault("Imported", []).append(f"`{address}`")
        if change.get("previous_address"):
            result.lines.setdefault("Moved", []).append(f"`{change['previous_address']}` to `{address}`")
        if "delete" in actions:
            rule = "replace" if "create" in actions else "remove"
            result.findings.append(Finding(rule, address))
            result.counts["destroy"] += 1
            result.lines.setdefault("Deleted" if rule == "remove" else "Replaced", []).append(f"`{address}`")
        if "forget" in actions:
            result.findings.append(Finding("forget", address))
            result.lines.setdefault("No longer managed", []).append(f"`{address}`")
        if "create" in actions:
            result.counts["add"] += 1
            if "delete" not in actions:
                result.lines.setdefault("Added", []).append(f"`{address}`")
        if "update" in actions:
            result.counts["change"] += 1
            unknown = detail.get("after_unknown") or {}
            names = [
                n for n in sorted({*before, *after}) if before.get(n) != after.get(n) and unknown.get(n) is not True
            ]
            result.lines.setdefault("Changed", []).append(f"`{address}`: {', '.join(names) or 'computed values'}")
        if actions & {"create", "update"}:
            result.findings += [Finding(rule, address) for rule in weaknesses(kind, after)]
        if kind == "ruleset" and "update" in actions:
            for name in dropped_rules(before, after):
                result.findings.append(Finding("remove-rule", f"{address} {name}"))
                # The name comes from Cloudflare, so keep it from being read as Markdown.
                shown = name.replace("`", "'")
                result.lines.setdefault("Rules deleted, turned off or no longer blocking", []).append(
                    f"`{address}`: `{shown}`"
                )
        if kind == "origin_tls_compliance_modes" and "update" in actions and drops_post_quantum(before, after):
            result.findings.append(Finding("no-post-quantum", address))
        if kind == "r2_bucket_lock" and "update" in actions and loosens_a_lock(before, after):
            result.findings.append(Finding("shorter-lock", address))
        if kind == "zero_trust_gateway_policy" and "update" in actions and is_softer(before, after):
            result.findings.append(Finding("remove-rule", address))
    outputs = [n for n, o in (plan.get("output_changes") or {}).items() if o["actions"] != ["no-op"]]
    if outputs:
        result.lines["Outputs"] = [", ".join(f"`{n}`" for n in sorted(outputs))]
    result.approved = {f: approvals[f] for f in result.findings if f in approvals}
    return result


ORDER = (
    "Deleted", "Replaced", "Rules deleted, turned off or no longer blocking", "No longer managed",
    "Changed", "Added", "Moved", "Imported", "Outputs",
)  # fmt: skip


def summary(title: str, result: Result) -> str:
    """Describe the plan in Markdown. It names what changes and never prints a value."""
    counts = result.counts
    text = [f"## {title}", ""]
    if result.is_empty:
        return "\n".join([*text, "No changes.", ""])
    text += [
        f"**{counts['add']} to add, {counts['change']} to change, {counts['destroy']} to destroy, "
        f"{counts['import']} to import**",
        "",
    ]
    if result.missing:
        text += ["### Stopped: not approved", "", "Fix these, or add the line to `approvals.txt` with a reason.", ""]
        text += [f"- `{f}  # <reason>`: this {RULES[f.rule]}" for f in result.missing] + [""]
    if result.approved:
        text += ["### Approved in approvals.txt", ""] + [f"- `{f}`: {why}" for f, why in result.approved.items()] + [""]
    for name in ORDER:
        if name in result.lines:
            text += [f"### {name}", "", *(f"- {line}" for line in result.lines[name]), ""]
    return "\n".join([*text, f"Fingerprint: `{result.fingerprint}`", ""])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check a Terraform plan in JSON for removals and weak settings.")
    parser.add_argument("plan", nargs="?", type=Path, help="the plan in JSON; leave it out to read standard input")
    parser.add_argument("--approvals", type=Path, default=Path("approvals.txt"))
    args = parser.parse_args(argv)
    try:
        text = args.plan.read_text(encoding="utf-8") if args.plan else sys.stdin.read()
        result = check(json.loads(text), read_approvals(args.approvals))
    except (PlanError, OSError, ValueError) as err:
        print(f"Stopped: {err}", file=sys.stderr)
        return 1
    print(summary("Plan", result))
    return 1 if result.missing else 0


if __name__ == "__main__":
    sys.exit(main())
