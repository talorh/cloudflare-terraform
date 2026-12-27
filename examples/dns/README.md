# DNS records

Manages the records of a zone, turns DNSSEC on, and sets what each new zone starts with.

**Plan:** All plans. [Internal DNS](https://developers.cloudflare.com/dns/internal-dns/) needs Enterprise.

## Before you apply

- If the zone already has records, bring them in with [discover](../../discover/README.md). Don't type them again.
- Copy your current values into `cloudflare_zone_dns_settings` before the first apply, because it can't be imported.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- Keys in `records` must stay the same. A new key deletes the record and makes another.
- After the first apply, add the DS record from the outputs at your registrar. To turn DNSSEC off later, remove the DS record there first and wait a day, or the domain stops resolving.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_account_dns_settings` | Account DNS Settings Write | Can't be imported |
| `cloudflare_account_dns_settings_internal_view` | DNS View Write | `<account_id>/<view_id>` |
| `cloudflare_dns_record` | DNS Write | `<zone_id>/<dns_record_id>` |
| `cloudflare_zone_dns_settings` | Zone DNS Settings Write | Can't be imported |
| `cloudflare_zone_dnssec` | DNS Write | `<zone_id>` |
<!-- table: end -->
