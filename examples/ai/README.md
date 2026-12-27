# AI Gateway, AI Search and AI security

Puts one control point in front of the AI models your apps use, searches your own documents, and checks prompts sent to your AI apps.

**Plan:** AI Gateway and AI Search are on all plans. For AI Security for Apps and charging AI agents, ask your account team.

## Before you apply

- Create an R2 token for AI Search, and set `TF_VAR_ai_search_api_key`.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- AI Gateway logs can hold prompts and answers. Decide how long to keep them before you send real customer data through it.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_ai_gateway` | AI Gateway Write | `<account_id>/<id>` |
| `cloudflare_ai_gateway_dynamic_routing` | AI Gateway Write | `<account_id>/<gateway_id>/<id>` |
| `cloudflare_ai_search_instance` | AI Search Write | `<account_id>/<id>` |
| `cloudflare_ai_search_namespace` | AI Search Write | `<account_id>/<name>` |
| `cloudflare_ai_search_token` | AI Search Write | `<account_id>/<id>` |
| `cloudflare_ai_security` | Firewall for AI Write | `<zone_id>` |
| `cloudflare_ai_security_custom_topics` | Firewall for AI Write | `<zone_id>` |
| `cloudflare_monetization_rules` | Payments Gateway Write | `<zone_id>` |
| `cloudflare_r2_bucket` | Workers R2 Storage Write | `<account_id>/<bucket_name>/<jurisdiction>` |
<!-- table: end -->
