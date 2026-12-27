# R2 storage

Creates a private bucket with retention, a custom domain and events, and streams data into it.

**Plan:** R2 is paid by use, with a free amount each month. Basin Pipelines needs Workers Paid.

## Before you apply

- If the data must stay in the EU, add `jurisdiction = "eu"` to every resource for the bucket now. It can't be changed later.
- Ask your records team how long each kind of file must be kept.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- **A lock stops every R2 key**, so nobody can change or delete a locked file with one. Someone with **Workers R2 Storage:
  Edit** can still take the rule off. Test with a short period.
- Terraform can't delete a lock rule. If you take it out of the code, it stays in Cloudflare until you delete it there.
- To move old files to cheaper storage, add a `storage_class_transitions` rule for `InfrequentAccess`. It's in beta, and
  Cloudflare refuses it in accounts that haven't joined.
- A custom domain makes the bucket public, unless you put [Access](../zero-trust-access/README.md) in front of it.
- Destroying the data catalog turns it off, and leaves an empty record that says `inactive`. Remove that with
  `cf basin-catalog delete <bucket>`.
- For Terraform state, see [Choose a home for state](../../docs/02-state.md) instead.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_pipeline` | Pipelines Write | `<account_id>/<pipeline_id>` |
| `cloudflare_pipeline_sink` | Pipelines Write | `<account_id>/<sink_id>` |
| `cloudflare_pipeline_stream` | Pipelines Write | `<account_id>/<stream_id>` |
| `cloudflare_queue` | Queues Write | `<account_id>/<queue_id>` |
| `cloudflare_r2_bucket` | Workers R2 Storage Write | `<account_id>/<bucket_name>/<jurisdiction>` |
| `cloudflare_r2_bucket_cors` | Workers R2 Storage Write | Can't be imported |
| `cloudflare_r2_bucket_event_notification` | Workers R2 Storage Write | Can't be imported |
| `cloudflare_r2_bucket_lifecycle` | Workers R2 Storage Write | Can't be imported |
| `cloudflare_r2_bucket_lock` | Workers R2 Storage Write | Can't be imported |
| `cloudflare_r2_bucket_sippy` | Workers R2 Storage Write | Can't be imported |
| `cloudflare_r2_custom_domain` | Workers R2 Storage Write | `<account_id>/<bucket_name>/<domain>` |
| `cloudflare_r2_data_catalog` | Workers R2 Data Catalog Write | `<account_id>/<bucket_name>` |
| `cloudflare_r2_managed_domain` | Workers R2 Storage Write | Can't be imported |
<!-- table: end -->
