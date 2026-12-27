# Data loss prevention

Finds card numbers, customer IDs and labelled documents in traffic, and blocks them.

**Plan:** An add-on to Zero Trust Enterprise. Other plans can use [two of Cloudflare's own profiles](https://developers.cloudflare.com/cloudflare-one/data-loss-prevention/).

## Before you apply

- Turn on TLS inspection in [zero-trust-gateway](../zero-trust-gateway/README.md). DLP can't read what isn't decrypted.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- A profile does nothing until a Gateway rule uses it.
- For exact-match data, make the dataset in the dashboard. Provider 5.30 [can't manage one](../../docs/coverage.md), and this keeps
  the real values out of your code and state.
- The sample patterns are examples. Test yours on real documents to see how often they are wrong.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_zero_trust_dlp_custom_entry` | Zero Trust Write | `<account_id>/<entry_id>` |
| `cloudflare_zero_trust_dlp_custom_profile` | Zero Trust Write | `<account_id>/<profile_id>` |
| `cloudflare_zero_trust_dlp_data_class` | Zero Trust Write | `<account_id>/<data_class_id>` |
| `cloudflare_zero_trust_dlp_data_tag` | Zero Trust Write | `<account_id>/<category_id>/<tag_id>` |
| `cloudflare_zero_trust_dlp_data_tag_category` | Zero Trust Write | `<account_id>/<category_id>` |
| `cloudflare_zero_trust_dlp_integration_entry` | Zero Trust Write | `<account_id>/<entry_id>` |
| `cloudflare_zero_trust_dlp_predefined_entry` | Zero Trust Write | `<account_id>/<entry_id>` |
| `cloudflare_zero_trust_dlp_predefined_profile` | Zero Trust Write | `<account_id>/<profile_id>` |
| `cloudflare_zero_trust_dlp_proximity_validator` | Zero Trust Write | `<account_id>/<validator_id>` |
| `cloudflare_zero_trust_dlp_sensitivity_group` | Zero Trust Write | `<account_id>/<sensitivity_group_id>` |
| `cloudflare_zero_trust_dlp_sensitivity_level` | Zero Trust Write | `<account_id>/<sensitivity_group_id>/<sensitivity_level_id>` |
| `cloudflare_zero_trust_dlp_sensitivity_level_order` | Zero Trust Write | `<account_id>/<sensitivity_group_id>` |
| `cloudflare_zero_trust_dlp_settings` | Zero Trust Write | `<account_id>` |
| `cloudflare_zero_trust_gateway_policy` | Zero Trust Write | `<account_id>/<rule_id>` |
<!-- table: end -->
