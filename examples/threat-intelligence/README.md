# Cloudforce One

Sends standing requests to Cloudflare's threat research team.

**Plan:** Cloudforce One is a paid product. Ask your account team.

## Before you apply

- Check how many requests you have left.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- Each request uses part of your quota.
- For an attack that is happening now, call your account team or support. Don't wait for a pipeline.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_cloudforce_one_request` | Cloudforce One Write | `<account_id>/<request_id>` |
| `cloudflare_cloudforce_one_request_asset` | Cloudforce One Write | `<account_id>/<request_id>/<asset_id>` |
| `cloudflare_cloudforce_one_request_message` | Cloudforce One Write | `<account_id>/<request_id>/<page>/<per_page>` |
| `cloudflare_cloudforce_one_request_priority` | Cloudforce One Write | `<account_id>/<priority_id>` |
<!-- table: end -->
