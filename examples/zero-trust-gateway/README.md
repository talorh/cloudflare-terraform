# Gateway

Filters DNS, web and network traffic for staff and offices.

**Plan:** All Zero Trust plans. Some rule types depend on yours.

## Before you apply

- Import `cloudflare_zero_trust_gateway_settings` first. Every Zero Trust account already has it.
- Install the Cloudflare certificate on every device before you set `inspect_tls = true`.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- With `inspect_tls` on and no certificate on a device, every website shows an error there.
- Rules run from the lowest precedence number. Leave gaps of 100 between them.
- Banking, health and legal sites often need a "do not inspect" rule. Ask your privacy team.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_zero_trust_connectivity_settings` | Zero Trust Write | `<account_id>` |
| `cloudflare_zero_trust_dns_location` | Zero Trust Write | `<account_id>/<location_id>` |
| `cloudflare_zero_trust_gateway_certificate` | Zero Trust Write | `<account_id>/<certificate_id>` |
| `cloudflare_zero_trust_gateway_logging` | Zero Trust Write | `<account_id>` |
| `cloudflare_zero_trust_gateway_pacfile` | Zero Trust Write | `<account_id>/<pacfile_id>` |
| `cloudflare_zero_trust_gateway_policy` | Zero Trust Write | `<account_id>/<rule_id>` |
| `cloudflare_zero_trust_gateway_proxy_endpoint` | Zero Trust Write | `<account_id>/<proxy_endpoint_id>` |
| `cloudflare_zero_trust_gateway_settings` | Zero Trust Write | `<account_id>` |
| `cloudflare_zero_trust_list` | Zero Trust Write | `<account_id>/<list_id>` |
<!-- table: end -->
