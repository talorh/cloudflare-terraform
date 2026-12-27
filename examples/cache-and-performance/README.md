# Cache and performance

Caches what is safe to cache, keeps accounts and checkouts out of the cache, and measures real page speed.

**Plan:** All plans for cache rules. Cache Reserve needs a paid plan. Argo Smart Routing and Cache Reserve are billed by use.

## Before you apply

- List the paths that must never be cached, such as anything behind a sign-in.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- The last matching cache rule wins, so keep the bypass rule at the end.
- A page that is cached by mistake can show one customer's details to another. Test signed-in pages before you widen a cache rule.
- Deleting Argo or Cache Reserve from the code doesn't stop the charges. [Turn it off first](../../docs/06-operations.md#turn-a-setting-off-before-you-remove-it).

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_argo_smart_routing` | Zone Settings Write | `<zone_id>` |
| `cloudflare_argo_tiered_caching` | Not documented | `<zone_id>` |
| `cloudflare_google_tag_gateway` | Zaraz Edit | `<zone_id>` |
| `cloudflare_observatory_scheduled_test` | Zone Settings Write | `<zone_id>/<url>` |
| `cloudflare_origin_cloud_region` | Zone Settings Write | `<zone_id>/<origin_ip>` |
| `cloudflare_regional_tiered_cache` | Zone Settings Write | `<zone_id>` |
| `cloudflare_ruleset`, `http_request_cache_settings` | Cache Settings Write | `zones/<zone_id>/<ruleset_id>` |
| `cloudflare_tiered_cache` | Zone Settings Write | `<zone_id>` |
| `cloudflare_web_analytics_rule` | Account Settings Write | Can't be imported |
| `cloudflare_web_analytics_site` | Account Settings Write | `<account_id>/<site_id>` |
| `cloudflare_zone_cache_reserve` | Zone Settings Write | `<zone_id>` |
| `cloudflare_zone_cache_variants` | Zone Settings Write | `<zone_id>` |
<!-- table: end -->
