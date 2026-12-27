# Your own IP addresses and data location

Announces your own IP range from Cloudflare, and keeps decryption inside one region.

**Plan:** Enterprise. Your own IPs and [Regional Services](https://developers.cloudflare.com/data-localization/regional-services/) are add-ons.

## Before you apply

- Ask your account team to validate the prefix and the letter of authority. Nothing here works before that.
- Import the prefix once it has been approved.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- Turning an advertisement on or off moves live traffic. Do it in a change window.
- Regional Services decides where traffic is decrypted. It doesn't decide where logs are kept, so set that too.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_address_map` | Address Maps Write | `<account_id>/<address_map_id>` |
| `cloudflare_byo_ip_prefix` | IP Prefixes: Write | `<account_id>/<prefix_id>` |
| `cloudflare_dls_prefix_binding` | DLS: Write | `<account_id>/<binding_id>` |
| `cloudflare_regional_hostname` | DLS: Write | `<zone_id>/<hostname>` |
<!-- table: end -->
