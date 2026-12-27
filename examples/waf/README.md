# WAF for one zone

Blocks attacks on one website: managed rules, custom rules, rate limits, uploads, leaked passwords and scripts.

**Plan:** All plans have custom rules. [Managed rules, rate limits and detections depend on your plan](https://developers.cloudflare.com/waf/). Upload scanning is an Enterprise add-on.

## Before you apply

- Import any ruleset that already exists. A zone has one for each phase, and creating a second fails.
- Put your own office ranges in `office_ranges`.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- `managed_rules_action = "log"` blocks nothing. After a week of clean logs, set it to `default`.
- Never change a rule's `ref`. A new `ref` deletes the rule and loses its history.
- `payload_public_key` encrypts what the logs keep. Give the private key to your security team only.
- To scan files that arrive inside JSON, run `cf content-scan expressions create`. [Provider 5.30 can't manage those](../../docs/coverage.md).

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_access_rule` | Account Firewall Access Rules Write | `zones/<zone_id>/<rule_id>` |
| `cloudflare_content_scanning` | Zone WAF Write | Can't be imported |
| `cloudflare_leaked_credential_check` | Zone WAF Write | `<zone_id>` |
| `cloudflare_leaked_credential_check_rule` | Zone WAF Write | `<zone_id>/<detection_id>` |
| `cloudflare_list` | Account Rule Lists Write | `<account_id>/<list_id>` |
| `cloudflare_list_item` | Account Rule Lists Write | `<account_id>/<list_id>/<item_id>` |
| `cloudflare_page_shield_policy` | Domain Page Shield | `<zone_id>/<policy_id>` |
| `cloudflare_ruleset`, `ddos_l7` | HTTP DDoS Managed Ruleset Write | `zones/<zone_id>/<ruleset_id>` |
| `cloudflare_ruleset`, `http_ratelimit` | Zone WAF Write | `zones/<zone_id>/<ruleset_id>` |
| `cloudflare_ruleset`, `http_request_firewall_custom` | Zone WAF Write | `zones/<zone_id>/<ruleset_id>` |
| `cloudflare_ruleset`, `http_request_firewall_managed` | Zone WAF Write | `zones/<zone_id>/<ruleset_id>` |
| `cloudflare_user_agent_blocking_rule` | Firewall Services Write | `<zone_id>/<ua_rule_id>` |
| `cloudflare_waf_payload_logging_key` | Firewall Services Write | Can't be imported |
| `cloudflare_zone_lockdown` | Firewall Services Write | `<zone_id>/<lock_downs_id>` |
<!-- table: end -->
