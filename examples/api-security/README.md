# API Shield

Lists your API endpoints, checks requests against your OpenAPI schema and your tokens, and scans for weaknesses.

**Plan:** Enterprise with the API Shield add-on. [Some limits apply on other plans](https://developers.cloudflare.com/api-shield/plans/).

## Before you apply

- Have your OpenAPI schema ready. Put it in place of `openapi.yaml`.
- Get the public key that signs your tokens from your identity provider.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- Everything starts by logging. Read the logs for a week, then block one endpoint at a time.
- `require_valid_jwt = true` turns away every call without a valid token, so change it last.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_api_shield` | Domain API Gateway | `<zone_id>` |
| `cloudflare_api_shield_operation` | Domain API Gateway | `<zone_id>/<operation_id>` |
| `cloudflare_api_shield_schema_validation_settings` | Domain API Gateway | `<zone_id>` |
| `cloudflare_schema_validation_operation_settings` | Domain API Gateway | Can't be imported |
| `cloudflare_schema_validation_schemas` | Domain API Gateway | `<zone_id>/<schema_id>` |
| `cloudflare_schema_validation_settings` | Domain API Gateway | Can't be imported |
| `cloudflare_token_validation_config` | Domain API Gateway | `<zone_id>/<config_id>` |
| `cloudflare_token_validation_rules` | Domain API Gateway | `<zone_id>/<rule_id>` |
| `cloudflare_vulnerability_scanner_credential` | Account API Gateway | `<account_id>/<credential_set_id>/<credential_id>` |
| `cloudflare_vulnerability_scanner_credential_set` | Account API Gateway | `<account_id>/<credential_set_id>` |
| `cloudflare_vulnerability_scanner_target_environment` | Account API Gateway | `<account_id>/<target_environment_id>` |
<!-- table: end -->
