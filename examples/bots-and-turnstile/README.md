# Bots and Turnstile

Challenges bots, and adds a check to your forms that doesn't annoy people.

**Plan:** Turnstile is on all plans. Bot Management is an Enterprise add-on, and [other plans have simpler settings](https://developers.cloudflare.com/bots/plans/).

## Before you apply

- Import `cloudflare_bot_management` first. Every zone already has one.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- The Turnstile secret is stored in state. Copy it from the dashboard to your vault, and never put it in the page.
- Turnstile does nothing until your server checks the result with Cloudflare.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_bot_management` | Bot Management Write | `<zone_id>` |
| `cloudflare_precursor` | Precursor Write | `<zone_id>/<cloudflare_version>` |
| `cloudflare_ruleset`, `http_request_firewall_custom` | Zone WAF Write | `zones/<zone_id>/<ruleset_id>` |
| `cloudflare_turnstile_widget` | Turnstile Sites Write | `<account_id>/<sitekey>` |
<!-- table: end -->
