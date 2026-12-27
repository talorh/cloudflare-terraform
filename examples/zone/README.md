# A zone with secure settings

Adds a domain to Cloudflare with strict TLS, HTTPS everywhere, and a hold that stops anyone else adding it. Start here.

**Plan:** All plans. [Zone holds](https://developers.cloudflare.com/fundamentals/account/account-security/zone-holds/) need Enterprise.

## Before you apply

- Not on Enterprise? Take out `cloudflare_zone_hold` in `zone.tf`, or the apply stops there.
- If the domain is already on Cloudflare, import it. Creating it again fails.
- Check that your origin has a valid certificate. The strict TLS setting refuses one that has expired.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- For a new domain, set the name servers from the outputs at your registrar. Nothing works until you do.
- Browsers remember HSTS. Raise `max_age` in steps, and turn on `preload` last.
- The hold also stops your own other accounts. Release it before you move the domain.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_managed_transforms` | Managed headers Write | `<zone_id>` |
| `cloudflare_nel_setting` | Zone Settings Write | `<zone_id>` |
| `cloudflare_security_txt` | Zone Settings Write | `<zone_id>` |
| `cloudflare_url_normalization_settings` | Zone Transform Rules Write | `<zone_id>` |
| `cloudflare_zone` | Zone Write | `<zone_id>` |
| `cloudflare_zone_hold` | Zone Write | `<zone_id>` |
| `cloudflare_zone_setting` | Zone Settings Write | `<zone_id>/<setting_id>` |
| `cloudflare_zone_tracing` | Zone Observability Write | `<zone_id>` |
| `cloudflare_zone_tracing_rules` | Zone Observability Write | `<zone_id>` |
<!-- table: end -->
