# CASB and risk scores

Scans SaaS and cloud accounts for risky settings, and raises a person's risk score when they behave oddly.

**Plan:** Enterprise for risk scores. CASB depends on your Zero Trust plan.

## Before you apply

- Create the IAM role that lets Cloudflare read your AWS account.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- The scan only reads. Fix what it finds in the other system.
- The webhook key is stored in state.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_zero_trust_casb_finding_type` | CASB Write | `<account_id>/<finding_type_id>` |
| `cloudflare_zero_trust_casb_integration` | CASB Write | `<account_id>/<id>` |
| `cloudflare_zero_trust_casb_policy` | CASB Write | `<account_id>/<policy_id>` |
| `cloudflare_zero_trust_casb_webhook` | CASB Write | `<account_id>/<webhook_id>` |
| `cloudflare_zero_trust_resource_library_application` | Resource Library Write | `<account_id>/<id>` |
| `cloudflare_zero_trust_risk_behavior` | Zero Trust Write | Can't be imported |
| `cloudflare_zero_trust_risk_scoring_integration` | Zero Trust Write | `<account_id>/<integration_id>` |
<!-- table: end -->
