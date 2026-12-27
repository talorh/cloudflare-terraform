# WAF for many zones

Writes one set of rules and runs it on every zone you name.

**Plan:** Enterprise.

## Before you apply

- Import the account's existing entry point for each phase. There can be only one.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- One mistake here reaches every zone. Start with `log`, and list one test domain in `production_domains`.
- Account rules run before the rules of the zone.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_ruleset`, `http_request_firewall_custom` | Account WAF Write | `accounts/<account_id>/<ruleset_id>` |
| `cloudflare_ruleset`, `http_request_firewall_managed` | Account WAF Write | `accounts/<account_id>/<ruleset_id>` |
<!-- table: end -->
