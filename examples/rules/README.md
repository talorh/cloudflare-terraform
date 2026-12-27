# Redirects, headers and other rules

Redirects old addresses, sets security headers, changes how requests reach your origin, and shows your own error pages.

**Plan:** All plans, with [limits on how many rules](https://developers.cloudflare.com/rules/) each plan has. Custom errors need a paid plan.

## Before you apply

- Import any ruleset that already exists. A zone has one for each phase, and creating a second fails.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- Rules run in order, so read the whole list before you add one.
- Use a 302 redirect while you test. Browsers remember a 301 for a long time.
- Cloudflare always sends its own `Server` header. A rule can't remove it.
- Page Rules are the older way. Account API tokens can't manage them.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_cloud_connector_rules` | Cloud Connector Write | `<zone_id>` |
| `cloudflare_custom_page_asset` | Account Custom Pages Write | `zones/<zone_id>/<asset_name>` |
| `cloudflare_custom_pages` | Custom Pages Write | `zones/<zone_id>/<identifier>` |
| `cloudflare_list` | Account Rule Lists Write | `<account_id>/<list_id>` |
| `cloudflare_page_rule` | Page Rules Write | `<zone_id>/<pagerule_id>` |
| `cloudflare_ruleset`, `http_config_settings` | Config Settings Write | `zones/<zone_id>/<ruleset_id>` |
| `cloudflare_ruleset`, `http_custom_errors` | Custom Errors Write | `zones/<zone_id>/<ruleset_id>` |
| `cloudflare_ruleset`, `http_request_dynamic_redirect` | Dynamic URL Redirects Write | `zones/<zone_id>/<ruleset_id>` |
| `cloudflare_ruleset`, `http_request_late_transform` | Zone Transform Rules Write | `zones/<zone_id>/<ruleset_id>` |
| `cloudflare_ruleset`, `http_request_origin` | Origin Write | `zones/<zone_id>/<ruleset_id>` |
| `cloudflare_ruleset`, `http_request_redirect` | Mass URL Redirects Write | `accounts/<account_id>/<ruleset_id>` |
| `cloudflare_ruleset`, `http_request_transform` | Zone Transform Rules Write | `zones/<zone_id>/<ruleset_id>` |
| `cloudflare_ruleset`, `http_response_compression` | Response Compression Write | `zones/<zone_id>/<ruleset_id>` |
| `cloudflare_ruleset`, `http_response_headers_transform` | Zone Transform Rules Write | `zones/<zone_id>/<ruleset_id>` |
| `cloudflare_snippet` | Snippets Write | `<zone_id>/<snippet_name>` |
| `cloudflare_snippet_rules` | Snippets Write | `<zone_id>` |
<!-- table: end -->
