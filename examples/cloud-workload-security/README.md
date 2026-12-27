# Cloud Workload Security

Checks API calls to Cloudflare, AWS and Google Cloud before they run, including the ones Terraform makes.

**Plan:** Ask your account team.

## Before you apply

- Decide where the proxy runs. It should sit beside your pipeline.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- `enforce` starts off, so nothing is blocked. Read the logs first.
- The proxy password is stored in state.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_zero_trust_cws_basic_auth_credential` | Cloud Workload Security Write | `<account_id>/<credential_id>` |
| `cloudflare_zero_trust_cws_basic_auth_secret` | Cloud Workload Security Write | `<account_id>/<credential_id>/<secret_id>` |
| `cloudflare_zero_trust_cws_deployment` | Cloud Workload Security Write | `<account_id>/<deployment_id>` |
| `cloudflare_zero_trust_cws_domain_acl` | Cloud Workload Security Write | `<account_id>/<domain_acl_id>` |
| `cloudflare_zero_trust_cws_policy` | Cloud Workload Security Write | `<account_id>/<policy_id>` |
| `cloudflare_zero_trust_cws_policy_set` | Cloud Workload Security Write | `<account_id>/<policy_set_id>` |
| `cloudflare_zero_trust_cws_rego_metadata` | Cloud Workload Security Write | `<account_id>/<rego_metadata_id>` |
| `cloudflare_zero_trust_cws_rego_module` | Cloud Workload Security Write | `<account_id>/<rego_module_id>` |
| `cloudflare_zero_trust_cws_tenant_structure` | Cloud Workload Security Write | `<account_id>/<structure_id>` |
| `cloudflare_zero_trust_cws_tenant_structure_node` | Cloud Workload Security Write | `<account_id>/<structure_id>/<node_id>` |
| `cloudflare_zero_trust_cws_workload` | Cloud Workload Security Write | `<account_id>/<workload_id>` |
<!-- table: end -->
