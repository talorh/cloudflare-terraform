"""Small Terraform plans, and what the checks must say about each. The Python and the OPA version share them."""

from __future__ import annotations

from typing import Any


def change(kind: str, actions: str, before: Any = None, after: Any = None, **more: Any) -> dict[str, Any]:
    return {
        "address": f"cloudflare_{kind}.x",
        "type": f"cloudflare_{kind}",
        "change": {"actions": actions.split("+"), "before": before, "after": after, **more},
    }


def rules(*items: dict[str, Any]) -> dict[str, Any]:
    return {"rules": list(items)}


BLOCK = {"ref": "admin", "action": "block", "enabled": True, "expression": "a"}
LOG = {**BLOCK, "action": "log"}
OTHER = {"ref": "other", "action": "block", "enabled": True, "expression": "b"}
MANAGED = {"ref": "managed", "action": "execute", "action_parameters": {"id": "1", "overrides": None}}
EVERYONE = [{"everyone": {}, "email": None}]
OPEN = {"decision": "allow", "include": EVERYONE}
STAFF = [{"everyone": None, "email": {"email": "a@example.com"}}]


def managed(**overrides: Any) -> dict[str, Any]:
    return {**MANAGED, "action_parameters": {"id": "1", "overrides": overrides}}


def lock(seconds: int | None = 90, **more: Any) -> dict[str, Any]:
    kind = {"type": "Age", "max_age_seconds": seconds} if seconds else {"type": "Indefinite"}
    return {"id": "keep", "enabled": True, "prefix": "logs/", "condition": kind, **more}


def locks(before: dict[str, Any], *after: dict[str, Any]) -> list[dict[str, Any]]:
    return [change("r2_bucket_lock", "update", rules(before), rules(*after))]


UNLOCKED = {"shorter-lock cloudflare_r2_bucket_lock.x"}
UNTIL_2030 = {"type": "Date", "date": "2030-01-01T00:00:00Z"}
UNTIL_2028 = {"type": "Date", "date": "2028-01-01T00:00:00Z"}

# name: (the changes in the plan, what must be found)
PLANS: dict[str, tuple[list[dict[str, Any]], set[str]]] = {
    "nothing": ([], set()),
    "add a record": ([change("dns_record", "create", None, {"name": "www"})], set()),
    "read only": ([change("zone", "read"), change("zone", "no-op", {"id": "1"}, {"id": "1"})], set()),
    "delete": ([change("dns_record", "delete", {"id": "1"})], {"remove cloudflare_dns_record.x"}),
    "replace": ([change("dns_record", "delete+create", {"id": "1"}, {})], {"replace cloudflare_dns_record.x"}),
    "replace, new one first": (
        [change("dns_record", "create+delete", {"id": "1"}, {})],
        {"replace cloudflare_dns_record.x"},
    ),
    "forget": ([change("dns_record", "forget", {"id": "1"})], {"forget cloudflare_dns_record.x"}),
    "delete a rule": (
        [change("ruleset", "update", rules(BLOCK, OTHER), rules(OTHER))],
        {"remove-rule cloudflare_ruleset.x admin"},
    ),
    "turn a rule off": (
        [change("ruleset", "update", rules(BLOCK), rules({**BLOCK, "enabled": False}))],
        {"remove-rule cloudflare_ruleset.x admin"},
    ),
    "stop blocking": (
        [change("ruleset", "update", rules(BLOCK), rules(LOG))],
        {"remove-rule cloudflare_ruleset.x admin"},
    ),
    "start blocking": ([change("ruleset", "update", rules(LOG), rules(BLOCK))], set()),
    "block to challenge": (
        [change("ruleset", "update", rules(BLOCK), rules({**BLOCK, "action": "managed_challenge"}))],
        set(),
    ),
    "managed rules to log only": (
        [change("ruleset", "update", rules(MANAGED), rules(managed(action="log")))],
        {"remove-rule cloudflare_ruleset.x managed"},
    ),
    "managed rules turned off by an override": (
        [change("ruleset", "update", rules(managed(action="block")), rules(managed(enabled=False)))],
        {"remove-rule cloudflare_ruleset.x managed"},
    ),
    "managed rules from log to their defaults": (
        [change("ruleset", "update", rules(managed(action="log")), rules(MANAGED))],
        set(),
    ),
    "managed rules that were already log only": (
        [change("ruleset", "update", rules(managed(action="log")), rules(managed(action="log", enabled=True)))],
        set(),
    ),
    "managed rules with a stricter override": (
        [change("ruleset", "update", rules(MANAGED), rules(managed(action="block")))],
        set(),
    ),
    "reorder rules": ([change("ruleset", "update", rules(BLOCK, OTHER), rules(OTHER, BLOCK))], set()),
    "delete a rule that was off": (
        [change("ruleset", "update", rules({**BLOCK, "enabled": False}), rules())],
        set(),
    ),
    "empty a ruleset": (
        [change("ruleset", "update", rules(BLOCK), {"rules": None})],
        {"remove-rule cloudflare_ruleset.x admin"},
    ),
    "rule without a ref": (
        [change("ruleset", "update", rules({"description": "old", "action": "block"}), rules())],
        {"remove-rule cloudflare_ruleset.x old"},
    ),
    "rule with a description on two lines": (
        [change("ruleset", "update", rules({"description": " old\n\n## rule ", "action": "block"}), rules())],
        {"remove-rule cloudflare_ruleset.x old ## rule"},
    ),
    "turn a gateway policy off": (
        [change("zero_trust_gateway_policy", "update", {**BLOCK}, {**BLOCK, "enabled": False})],
        {"remove-rule cloudflare_zero_trust_gateway_policy.x"},
    ),
    "gateway block to allow": (
        [change("zero_trust_gateway_policy", "update", {**BLOCK}, {**BLOCK, "action": "allow"})],
        {"remove-rule cloudflare_zero_trust_gateway_policy.x"},
    ),
    "flexible TLS": (
        [change("zone_setting", "create", None, {"setting_id": "ssl", "value": "flexible"})],
        {"weak-tls cloudflare_zone_setting.x"},
    ),
    "HTTP allowed again": (
        [change("zone_setting", "update", {}, {"setting_id": "always_use_https", "value": "off"})],
        {"weak-tls cloudflare_zone_setting.x"},
    ),
    "strict TLS": ([change("zone_setting", "create", None, {"setting_id": "ssl", "value": "strict"})], set()),
    "TLS 1.0": (
        [change("zone_setting", "update", {}, {"setting_id": "min_tls_version", "value": "1.0"})],
        {"weak-tls cloudflare_zone_setting.x"},
    ),
    "TLS 1.1 on one host": (
        [change("hostname_tls_setting", "create", None, {"setting_id": "min_tls_version", "value": "1.1"})],
        {"weak-tls cloudflare_hostname_tls_setting.x"},
    ),
    "TLS 1.0 on a bucket's own domain": (
        [change("r2_custom_domain", "create", None, {"min_tls": "1.0"})],
        {"weak-tls cloudflare_r2_custom_domain.x"},
    ),
    "TLS 1.1 for a customer's hostname": (
        [change("custom_hostname", "update", {}, {"ssl": {"settings": {"min_tls_version": "1.1"}}})],
        {"weak-tls cloudflare_custom_hostname.x"},
    ),
    "TLS 1.2 on both": (
        [
            change("r2_custom_domain", "create", None, {"min_tls": "1.2"}),
            change("custom_hostname", "create", None, {"ssl": {"settings": {"min_tls_version": "1.2"}}}),
        ],
        set(),
    ),
    "TLS 1.3 turned off": (
        [change("zone_setting", "update", {}, {"setting_id": "tls_1_3", "value": "off"})],
        {"no-post-quantum cloudflare_zone_setting.x"},
    ),
    "TLS 1.3 with early data": (
        [change("zone_setting", "update", {}, {"setting_id": "tls_1_3", "value": "zrt"})],
        set(),
    ),
    "TLS 1.3 off for a customer's hostname": (
        [change("custom_hostname", "create", None, {"ssl": {"settings": {"tls_1_3": "off"}}})],
        {"no-post-quantum cloudflare_custom_hostname.x"},
    ),
    "a customer's hostname with no TLS settings": (
        [change("custom_hostname", "create", None, {"ssl": {"settings": None}}), change("custom_hostname", "update")],
        set(),
    ),
    "origin no longer needs post-quantum": (
        [change("origin_tls_compliance_modes", "update", {"value": ["fips", "pqh"]}, {"value": ["fips"]})],
        {"no-post-quantum cloudflare_origin_tls_compliance_modes.x"},
    ),
    "origin requirement cleared": (
        [change("origin_tls_compliance_modes", "update", {"value": ["pqh"]}, {"value": None})],
        {"no-post-quantum cloudflare_origin_tls_compliance_modes.x"},
    ),
    "origin starts without a requirement": (
        [change("origin_tls_compliance_modes", "create", None, {"value": []})],
        set(),
    ),
    "origin now needs post-quantum": (
        [change("origin_tls_compliance_modes", "update", {"value": []}, {"value": ["pqh"]})],
        set(),
    ),
    "origin key exchange no longer automatic": (
        [change("zone_auto_origin_tls_kex", "update", {"enabled": True}, {"enabled": False})],
        {"no-post-quantum cloudflare_zone_auto_origin_tls_kex.x"},
    ),
    "origin key exchange automatic": (
        [change("zone_auto_origin_tls_kex", "create", None, {"enabled": True})],
        set(),
    ),
    "devices moved to WireGuard": (
        [change("zero_trust_device_default_profile", "update", {}, {"tunnel_protocol": "wireguard"})],
        {"no-post-quantum cloudflare_zero_trust_device_default_profile.x"},
    ),
    "a device profile made with WireGuard": (
        [change("zero_trust_device_custom_profile", "create", None, {"tunnel_protocol": "wireguard"})],
        {"no-post-quantum cloudflare_zero_trust_device_custom_profile.x"},
    ),
    "devices on MASQUE": (
        [change("zero_trust_device_custom_profile", "create", None, {"tunnel_protocol": "masque"})],
        set(),
    ),
    "a setting whose value is an object": (
        [change("zone_setting", "create", None, {"setting_id": "security_header", "value": {"enabled": True}})],
        set(),
    ),
    "DNSSEC off": (
        [change("zone_dnssec", "update", {"status": "active"}, {"status": "disabled"})],
        {"no-dnssec cloudflare_zone_dnssec.x"},
    ),
    "no 2FA": (
        [change("account", "update", {}, {"settings": {"enforce_twofactor": False}})],
        {"no-2fa cloudflare_account.x"},
    ),
    "account without settings": ([change("account", "update", {}, {"settings": None})], set()),
    "open Access policy": (
        [change("zero_trust_access_policy", "create", None, {"decision": "bypass", "include": EVERYONE})],
        {"public-access cloudflare_zero_trust_access_policy.x"},
    ),
    "everyone, but only with a certificate": (
        [change("zero_trust_access_policy", "create", None, {**OPEN, "require": [{"certificate": {}}]})],
        set(),
    ),
    "staff only": (
        [change("zero_trust_access_policy", "create", None, {"decision": "allow", "include": STAFF, "require": None})],
        set(),
    ),
    "everyone, with no sign-in": (
        [change("zero_trust_access_policy", "create", None, {"decision": "non_identity", "include": EVERYONE})],
        {"public-access cloudflare_zero_trust_access_policy.x"},
    ),
    "everyone, but only if they are anyone": (
        [change("zero_trust_access_policy", "create", None, {**OPEN, "require": EVERYONE})],
        {"public-access cloudflare_zero_trust_access_policy.x"},
    ),
    "open policy inside an application": (
        [change("zero_trust_access_application", "create", None, {"policies": [{"id": "1"}, OPEN]})],
        {"public-access cloudflare_zero_trust_access_application.x"},
    ),
    "application that only names its policies": (
        [
            change("zero_trust_access_application", "create", None, {"policies": [{"id": "1", "precedence": 1}]}),
            change("zero_trust_access_application", "update", {}, {"policies": None}),
        ],
        set(),
    ),
    "deny everyone": (
        [change("zero_trust_access_policy", "create", None, {"decision": "deny", "include": EVERYONE})],
        set(),
    ),
    "public bucket": (
        [change("r2_managed_domain", "create", None, {"enabled": True})],
        {"public-bucket cloudflare_r2_managed_domain.x"},
    ),
    "lock for less time": (locks(lock(90), lock(30)), UNLOCKED),
    "lock until an earlier date": (locks(lock(condition=UNTIL_2030), lock(condition=UNTIL_2028)), UNLOCKED),
    "lock forever, then for a time": (locks(lock(None), lock(90)), UNLOCKED),
    "lock turned off": (locks(lock(), lock(enabled=False)), UNLOCKED),
    "lock rule taken out": (locks(lock()), UNLOCKED),
    "lock moved to another prefix": (locks(lock(), lock(prefix="other/")), UNLOCKED),
    "lock for a different kind of time": (locks(lock(), lock(condition=UNTIL_2030)), UNLOCKED),
    "lock for longer": (locks(lock(90), lock(120)), set()),
    "lock until a later date": (locks(lock(condition=UNTIL_2028), lock(condition=UNTIL_2030)), set()),
    "lock for a time, then forever": (locks(lock(90), lock(None)), set()),
    "lock the whole bucket": (locks(lock(), lock(prefix="", id="new")), set()),
    "lock that was already off": (locks(lock(enabled=False), lock(30, enabled=False)), set()),
    "endless token": (
        [change("account_token", "create", None, {"name": "ci"})],
        {"endless-token cloudflare_account_token.x"},
    ),
    "token with an end date": (
        [change("api_token", "create", None, {"expires_on": "2027-01-01T00:00:00Z"})],
        set(),
    ),
    "skip everything": (
        [change("ruleset", "create", None, rules({"ref": "s", "action": "skip", "expression": "(true)"}))],
        {"skip-everything cloudflare_ruleset.x"},
    ),
    "skip one path": (
        [change("ruleset", "create", None, rules({"ref": "s", "action": "skip", "expression": "a eq b"}))],
        set(),
    ),
}
