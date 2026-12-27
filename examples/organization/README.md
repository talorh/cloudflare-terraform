# Organizations and shared rules

Groups many accounts under one organisation, and shares a WAF ruleset with them.

**Plan:** [Enterprise customers and partners](https://developers.cloudflare.com/fundamentals/organizations/).

## Before you apply

- Most of these resources don't accept an API token. Use the Global API key with `CLOUDFLARE_API_KEY` and `CLOUDFLARE_EMAIL`, from an account kept for this one job. Run it by hand, never from a pipeline.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- The Global API key can do everything its owner can. Roll it as soon as you finish.
- A shared ruleset takes over the account-level custom rules of each account that receives it. Move their own rules into it first.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_organization` | User Details Write | `<organization_id>` |
| `cloudflare_organization_profile` | Global API key | Can't be imported |
| `cloudflare_ruleset`, `http_request_firewall_custom` | Account WAF Write | `accounts/<account_id>/<ruleset_id>` |
| `cloudflare_share` | Global API key | `<account_id>/<share_id>` |
| `cloudflare_share_recipient` | Global API key | `<account_id>/<share_id>/<recipient_id>` |
| `cloudflare_share_resource` | Global API key | `<account_id>/<share_id>/<share_resource_id>` |
<!-- table: end -->
