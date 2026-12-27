# Certificates and TLS

Orders certificates, brings your own, sets which TLS versions you accept, and secures the link to your origin.

**Plan:** Advanced certificates are an add-on. Your own certificates need Business or Enterprise. Keyless SSL needs Enterprise.

## Before you apply

- It takes two applies for your own certificate. The first creates the CSR. Have your authority sign it, set `custom_certificate`, and apply again.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- Set the zone to **Full (strict)** once the origin has a valid certificate. Anything lower doesn't check who the origin is.
- Before you raise the minimum TLS version, check the logs for clients that still use an old one.
- No private key passes through Terraform here.
- Visitors get post-quantum key exchange whenever TLS 1.3 is on. `origin.tf` requires it from your origin too. Test the origin
  first, with OpenSSL 3.5 or later: `openssl s_client -connect <origin IP>:443 -servername <hostname> -groups X25519MLKEM768`.
  If the handshake fails, set `value = []` and Cloudflare uses it only where the origin can.
- The trust store also takes an ML-DSA certificate, which makes the check of your origin's identity post-quantum as well.
  [Post-quantum](../../docs/post-quantum.md) covers every connection.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_certificate_pack` | SSL and Certificates Write | `<zone_id>/<certificate_pack_id>` |
| `cloudflare_ct_alerting` | SSL and Certificates Write | `<zone_id>` |
| `cloudflare_custom_csr` | Account: SSL and Certificates Write | `zones/<zone_id>/<custom_csr_id>` |
| `cloudflare_custom_origin_trust_store` | SSL and Certificates Write | `<zone_id>/<custom_origin_trust_store_id>` |
| `cloudflare_custom_ssl` | SSL and Certificates Write | `<zone_id>/<custom_certificate_id>` |
| `cloudflare_hostname_tls_setting` | SSL and Certificates Write | `<zone_id>/<setting_id>/<hostname>` |
| `cloudflare_keyless_certificate` | SSL and Certificates Write | `<zone_id>/<keyless_certificate_id>` |
| `cloudflare_origin_ca_certificate` | SSL and Certificates Write | `<certificate_id>` |
| `cloudflare_origin_tls_compliance_modes` | Zone Settings Write | `<zone_id>` |
| `cloudflare_total_tls` | SSL and Certificates Write | `<zone_id>` |
| `cloudflare_universal_ssl_setting` | SSL and Certificates Write | `<zone_id>` |
| `cloudflare_zone_auto_origin_tls_kex` | Zone Settings Write | `<zone_id>` |
<!-- table: end -->
