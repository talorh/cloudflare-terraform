# Client certificates and origin pulls

Checks certificates in both directions: callers prove who they are to Cloudflare, and Cloudflare proves who it is to your origin.

**Plan:** All plans for certificates from Cloudflare's own CA. Your own CA needs Enterprise.

## Before you apply

- Have your CA certificate and the origin pull certificate ready, and set `TF_VAR_origin_pull_private_key`.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- Asking for a certificate isn't enough. The custom rule in `clients.tf` is what turns callers away.
- Turn authenticated origin pulls on at Cloudflare first, then require the certificate at your origin. The other order causes an outage.
- To remove your own CA, set `hostnames = []` and apply first. The provider doesn't clear the list, and Cloudflare won't delete a CA that is in use.
- The private key is stored in state.
- Authenticated origin pulls also take an ML-DSA certificate, which makes the check post-quantum. Your origin needs OpenSSL 3.5
  or later to verify it. See [post-quantum](../../docs/post-quantum.md).

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_authenticated_origin_pulls` | SSL and Certificates Write | `<zone_id>/<hostname>` |
| `cloudflare_authenticated_origin_pulls_certificate` | SSL and Certificates Write | `<zone_id>/<certificate_id>` |
| `cloudflare_authenticated_origin_pulls_hostname_certificate` | SSL and Certificates Write | `<zone_id>/<certificate_id>` |
| `cloudflare_authenticated_origin_pulls_settings` | SSL and Certificates Write | `<zone_id>` |
| `cloudflare_certificate_authorities_hostname_associations` | SSL and Certificates Write | `<zone_id>` |
| `cloudflare_client_certificate` | SSL and Certificates Write | `<zone_id>/<client_certificate_id>` |
| `cloudflare_mtls_certificate` | Account: SSL and Certificates Write | `<account_id>/<mtls_certificate_id>` |
| `cloudflare_ruleset`, `http_request_firewall_custom` | Zone WAF Write | `zones/<zone_id>/<ruleset_id>` |
<!-- table: end -->
