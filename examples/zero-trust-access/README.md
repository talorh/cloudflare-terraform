# Access

Puts sign-in in front of private apps, SSH servers and AI tools, using your own identity provider.

**Plan:** All Zero Trust plans. [Some features need Enterprise](https://developers.cloudflare.com/cloudflare-one/access-controls/).

## Before you apply

- Create the app registration in Microsoft Entra ID, and set `TF_VAR_entra_client_secret`.
- Import `cloudflare_zero_trust_organization` first. Every Zero Trust account already has one.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- Keep a second way to sign in, such as a one-time PIN for two administrators, so a broken identity provider doesn't lock everyone out.
- `everyone` in an allow policy means the whole internet.
- The identity provider's secret and the service token's secret are stored in state.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_zero_trust_access_ai_controls_mcp_portal` | MCP Portals Write | `<account_id>/<id>` |
| `cloudflare_zero_trust_access_ai_controls_mcp_server` | MCP Portals Write | `<account_id>/<id>` |
| `cloudflare_zero_trust_access_application` | Access: Apps and Policies Write | `accounts/<account_id>/<app_id>` |
| `cloudflare_zero_trust_access_custom_page` | Access: Custom Pages Write | `<account_id>/<custom_page_id>` |
| `cloudflare_zero_trust_access_group` | Access: Organizations, Identity Providers, and Groups Write | `accounts/<account_id>/<group_id>` |
| `cloudflare_zero_trust_access_identity_provider` | Access: Organizations, Identity Providers, and Groups Write | `accounts/<account_id>/<identity_provider_id>` |
| `cloudflare_zero_trust_access_infrastructure_target` | Zero Trust Write | `<account_id>/<target_id>` |
| `cloudflare_zero_trust_access_key_configuration` | Access: Organizations, Identity Providers, and Groups Write | `<account_id>` |
| `cloudflare_zero_trust_access_mtls_certificate` | Access: Mutual TLS Certificates Write | `accounts/<account_id>/<certificate_id>` |
| `cloudflare_zero_trust_access_mtls_hostname_settings` | Access: Mutual TLS Certificates Write | `accounts/<account_id>` |
| `cloudflare_zero_trust_access_policy` | Access: Apps and Policies Write | `<account_id>/<policy_id>` |
| `cloudflare_zero_trust_access_service_token` | Access: Service Tokens Write | `accounts/<account_id>/<service_token_id>` |
| `cloudflare_zero_trust_access_short_lived_certificate` | Access: Apps and Policies Write | `accounts/<account_id>/<app_id>` |
| `cloudflare_zero_trust_access_tag` | Access: Apps and Policies Write | `<account_id>/<tag_name>` |
| `cloudflare_zero_trust_organization` | Access: Organizations, Identity Providers, and Groups Write | `<account_id>` |
<!-- table: end -->
