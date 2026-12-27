# Devices

Controls the Cloudflare One Client on laptops: what it routes, what it checks, and which version it runs.

**Plan:** All Zero Trust plans. Some posture checks and limits depend on yours.

## Before you apply

- Import `cloudflare_zero_trust_device_default_profile` and `cloudflare_zero_trust_device_settings` first. They already exist.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- The default profile reaches every device within minutes. Try a change in a custom profile for your own team first.
- Everything in the `exclude` list goes around Cloudflare. Everything not in an `include` list does too, so use only one of them.
- The CrowdStrike secret is stored in state.
- Every profile sets `tunnel_protocol = "masque"`, which gives devices post-quantum key exchange. WireGuard has none, so the
  plan check stops a profile that moves to it.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_zero_trust_device_custom_profile` | Zero Trust Write | `<account_id>/<policy_id>` |
| `cloudflare_zero_trust_device_custom_profile_local_domain_fallback` | Zero Trust Write | `<account_id>/<policy_id>` |
| `cloudflare_zero_trust_device_default_profile` | Zero Trust Write | `<account_id>` |
| `cloudflare_zero_trust_device_default_profile_certificates` | SSL and Certificates Write | Can't be imported |
| `cloudflare_zero_trust_device_default_profile_local_domain_fallback` | Zero Trust Write | `<account_id>` |
| `cloudflare_zero_trust_device_deployment_groups` | Zero Trust Write | `<account_id>/<group_id>` |
| `cloudflare_zero_trust_device_ip_profile` | Zero Trust Write | `<account_id>/<profile_id>` |
| `cloudflare_zero_trust_device_managed_networks` | Zero Trust Write | `<account_id>/<network_id>` |
| `cloudflare_zero_trust_device_posture_integration` | Zero Trust Write | `<account_id>/<integration_id>` |
| `cloudflare_zero_trust_device_posture_rule` | Zero Trust Write | `<account_id>/<rule_id>` |
| `cloudflare_zero_trust_device_settings` | Zero Trust Write | `<account_id>` |
| `cloudflare_zero_trust_device_subnet` | Cloudflare One Networks Write | `<account_id>/<subnet_id>` |
| `cloudflare_zero_trust_dex_rule` | Cloudflare DEX Write | `<account_id>/<rule_id>` |
| `cloudflare_zero_trust_dex_test` | Cloudflare DEX Write | `<account_id>/<dex_test_id>` |
<!-- table: end -->
