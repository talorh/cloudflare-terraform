# The rules of tools/plan_check.py, for HCP Terraform. The same test plans check both, so they can't drift apart.
package terraform.policies.cloudflare

import rego.v1

deny contains sprintf("%s %s", [rule, target]) if some [rule, target] in findings

changes := object.get(input.plan, "resource_changes", [])

writes(change) if {
	some action in change.change.actions
	action in {"create", "update"}
}

is(change, kind) if change.type == sprintf("cloudflare_%s", [kind])

findings contains ["remove", change.address] if {
	some change in changes
	"delete" in change.change.actions
	not "create" in change.change.actions
}

findings contains ["replace", change.address] if {
	some change in changes
	"delete" in change.change.actions
	"create" in change.change.actions
}

findings contains ["forget", change.address] if {
	some change in changes
	"forget" in change.change.actions
}

# A rule removed from a ruleset shows only as an update, so compare the rules before and after.
findings contains ["remove-rule", sprintf("%s %s", [change.address, key])] if {
	some change in changes
	is(change, "ruleset")
	"update" in change.change.actions
	some rule in active_rules(change.change.before)
	key := rule_key(rule)
	count([r | some r in active_rules(change.change.after); rule_key(r) == key; not softer(rule, r)]) == 0
}

findings contains ["remove-rule", change.address] if {
	some change in changes
	is(change, "zero_trust_gateway_policy")
	"update" in change.change.actions
	softer(change.change.before, change.change.after)
}

findings contains ["shorter-lock", change.address] if {
	some change in changes
	is(change, "r2_bucket_lock")
	"update" in change.change.actions
	some before in active_rules(change.change.before)
	count([after | some after in active_rules(change.change.after); still_locks(before, after)]) == 0
}

findings contains ["weak-tls", change.address] if {
	some change in changes
	writes(change)
	is(change, "zone_setting")
	change.change.after.setting_id == "ssl"
	change.change.after.value in {"off", "flexible"}
}

findings contains ["weak-tls", change.address] if {
	some change in changes
	writes(change)
	some kind in {"zone_setting", "hostname_tls_setting"}
	is(change, kind)
	change.change.after.setting_id == "min_tls_version"
	change.change.after.value in {"1.0", "1.1"}
}

findings contains ["weak-tls", change.address] if {
	some change in changes
	writes(change)
	is(change, "r2_custom_domain")
	change.change.after.min_tls in {"1.0", "1.1"}
}

findings contains ["weak-tls", change.address] if {
	some change in changes
	writes(change)
	is(change, "custom_hostname")
	object_of(object_of(change.change.after, "ssl"), "settings").min_tls_version in {"1.0", "1.1"}
}

findings contains ["weak-tls", change.address] if {
	some change in changes
	writes(change)
	is(change, "zone_setting")
	change.change.after.setting_id == "always_use_https"
	change.change.after.value == "off"
}

# Visitors get post-quantum key exchange only over TLS 1.3, and devices only over MASQUE.
findings contains ["no-post-quantum", change.address] if {
	some change in changes
	writes(change)
	is(change, "zone_setting")
	change.change.after.setting_id == "tls_1_3"
	change.change.after.value == "off"
}

findings contains ["no-post-quantum", change.address] if {
	some change in changes
	writes(change)
	is(change, "custom_hostname")
	object_of(object_of(change.change.after, "ssl"), "settings").tls_1_3 == "off"
}

findings contains ["no-post-quantum", change.address] if {
	some change in changes
	writes(change)
	is(change, "zone_auto_origin_tls_kex")
	change.change.after.enabled == false
}

findings contains ["no-post-quantum", change.address] if {
	some change in changes
	writes(change)
	some kind in {"zero_trust_device_default_profile", "zero_trust_device_custom_profile"}
	is(change, kind)
	change.change.after.tunnel_protocol == "wireguard"
}

# A requirement that is taken away shows only as an update, so compare the values before and after.
findings contains ["no-post-quantum", change.address] if {
	some change in changes
	is(change, "origin_tls_compliance_modes")
	"update" in change.change.actions
	"pqh" in list_of(change.change.before, "value")
	not "pqh" in list_of(change.change.after, "value")
}

findings contains ["no-dnssec", change.address] if {
	some change in changes
	writes(change)
	is(change, "zone_dnssec")
	change.change.after.status == "disabled"
}

findings contains ["no-2fa", change.address] if {
	some change in changes
	writes(change)
	is(change, "account")
	change.change.after.settings.enforce_twofactor == false
}

findings contains ["public-access", change.address] if {
	some change in changes
	writes(change)
	is(change, "zero_trust_access_policy")
	lets_anyone_in(change.change.after)
}

# An application can hold its own policies, or name ones made elsewhere.
findings contains ["public-access", change.address] if {
	some change in changes
	writes(change)
	is(change, "zero_trust_access_application")
	some policy in list_of(change.change.after, "policies")
	lets_anyone_in(policy)
}

findings contains ["public-bucket", change.address] if {
	some change in changes
	writes(change)
	is(change, "r2_managed_domain")
	change.change.after.enabled == true
}

findings contains ["endless-token", change.address] if {
	some change in changes
	writes(change)
	some kind in {"account_token", "api_token"}
	is(change, kind)
	object.get(change.change.after, "expires_on", null) in {null, ""}
}

findings contains ["skip-everything", change.address] if {
	some change in changes
	writes(change)
	is(change, "ruleset")
	some rule in active_rules(change.change.after)
	rule.action == "skip"
	trim(rule.expression, "() ") == "true"
}

# Service Auth, called non_identity, asks for no sign-in.
lets_anyone_in(policy) if {
	policy.decision in {"allow", "bypass", "non_identity"}
	some rule in list_of(policy, "include")
	is_everyone(rule)
	count([limit | some limit in list_of(policy, "require"); not is_everyone(limit)]) == 0
}

is_everyone(rule) if object.get(rule, "everyone", null) != null

# A rule is softer if it was on and is now off, or used to stop traffic and now doesn't.
softer(before, after) if {
	object.get(before, "enabled", null) != false
	object.get(after, "enabled", null) == false
}

softer(before, after) if {
	object.get(before, "enabled", null) != false
	before.action in stops
	not after.action in stops
}

# Managed rules keep the action "execute". An override is what turns them off, or makes them only log.
softer(before, after) if {
	object.get(before, "enabled", null) != false
	quiet(overrides_of(after))
	not quiet(overrides_of(before))
}

stops := {"block", "managed_challenge", "challenge", "js_challenge"}

quiet(override) if object.get(override, "enabled", null) == false

quiet(override) if {
	action := object.get(override, "action", null)
	action != null
	not action in stops
}

overrides_of(rule) := object_of(object_of(rule, "action_parameters"), "overrides")

object_of(thing, name) := value if {
	value := object.get(thing, name, null)
	value != null
} else := {}

# A bucket lock rule still does its job if it covers at least the same files, for at least as long.
still_locks(before, after) if {
	covers(before, after)
	after.condition.type == "Indefinite"
}

still_locks(before, after) if {
	covers(before, after)
	some type, limit in {"Age": "max_age_seconds", "Date": "date"}
	before.condition.type == type
	after.condition.type == type
	after.condition[limit] >= before.condition[limit]
}

covers(before, after) if startswith(prefix_of(before), prefix_of(after))

prefix_of(rule) := value if {
	value := object.get(rule, "prefix", null)
	value != null
} else := ""

list_of(thing, name) := value if {
	value := object.get(thing, name, null)
	value != null
} else := []

active_rules(ruleset) := [rule |
	some rule in list_of(ruleset, "rules")
	object.get(rule, "enabled", null) != false
]

# Name a rule by the first of these that it has, on one line.
rule_key(rule) := trim_space(regex.replace(
	[value |
		some name in ["ref", "description", "expression", "id"]
		value := object.get(rule, name, null)
		not value in {null, ""}
	][0],
	`\s+`, " ",
))
