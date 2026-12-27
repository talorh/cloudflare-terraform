# Logs

Sends request logs and audit logs to your own storage or SIEM.

**Plan:** Logpush [depends on your plan and the dataset](https://developers.cloudflare.com/logs/logpush/).

## Before you apply

- Create the bucket, and set `TF_VAR_logpush_destination` with its address and credentials.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- It takes two applies. The first writes a token to your bucket. Read it there, set `TF_VAR_logpush_ownership_token` and `create_jobs = true`, and apply again.
- The destination holds credentials and is stored in state.
- Logs hold personal information, such as IP addresses. Set how long the bucket keeps them.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_field_extractor` | Not documented | `<account_id>/<extractor>` |
| `cloudflare_log_explorer_dataset` | Logs Write | `zones/<zone_id>/<dataset_id>` |
| `cloudflare_logpull_retention` | Logs Write | `<zone_id>` |
| `cloudflare_logpush_job` | Logs Write | `accounts/<account_id>/<job_id>` |
| `cloudflare_logpush_job` | Logs Write | `zones/<zone_id>/<job_id>` |
| `cloudflare_logpush_ownership_challenge` | Logs Write | Can't be imported |
| `cloudflare_ruleset`, `http_log_custom_fields` | Logs Write | `zones/<zone_id>/<ruleset_id>` |
<!-- table: end -->
