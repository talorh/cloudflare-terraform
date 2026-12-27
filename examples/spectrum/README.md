# Spectrum

Puts DDoS protection in front of services that aren't websites, such as SFTP.

**Plan:** Paid plans for some protocols. [Any other port needs the Enterprise add-on](https://developers.cloudflare.com/spectrum/).

## Before you apply

- Allow only Cloudflare's addresses at the origin, or attackers can go around it.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- With `proxy_protocol` off, your server sees Cloudflare's address and not the visitor's.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_spectrum_application` | Zone Settings Write | `<zone_id>/<app_id>` |
<!-- table: end -->
