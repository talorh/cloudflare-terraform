# Workers and their storage

Runs a small API on Workers with a database, a queue, secrets and a schedule.

**Plan:** Workers Free or Workers Paid, depending on [how much you use](https://developers.cloudflare.com/workers/platform/pricing/).

## Before you apply

- Decide who deploys the code. If your developers use `cf` or Wrangler, manage only the storage and routes here, because two tools that deploy one Worker overwrite each other.
- An account has one secrets store. If yours has one already, take out `cloudflare_secrets_store` and use the ID of the one you have. Provider 5.30 can't import it.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- The secrets store value and the database password are stored in state. For production, set them outside Terraform.
- D1 and KV keep data. `prevent_destroy` stops Terraform deleting them by accident.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_d1_database` | D1 Write | `<account_id>/<database_id>` |
| `cloudflare_hyperdrive_config` | Hyperdrive Write | `<account_id>/<hyperdrive_id>` |
| `cloudflare_queue` | Queues Write | `<account_id>/<queue_id>` |
| `cloudflare_queue_consumer` | Queues Write | `<account_id>/<queue_id>/<consumer_id>` |
| `cloudflare_secrets_store` | Secrets Store Write | `<account_id>/<store_id>` |
| `cloudflare_secrets_store_secret` | Secrets Store Write | `<account_id>/<store_id>/<secret_id>` |
| `cloudflare_workers_cron_trigger` | Workers Scripts Write | `<account_id>/<script_name>` |
| `cloudflare_workers_custom_domain` | Workers Scripts Write | `<account_id>/<domain_id>` |
| `cloudflare_workers_kv` | Workers KV Storage Write | `<account_id>/<namespace_id>/<key_name>` |
| `cloudflare_workers_kv_namespace` | Workers KV Storage Write | `<account_id>/<namespace_id>` |
| `cloudflare_workers_route` | Workers Routes Write | `<zone_id>/<route_id>` |
| `cloudflare_workers_script` | Workers Scripts Write | `<account_id>/<script_name>` |
| `cloudflare_workers_script_subdomain` | Workers Scripts Write | `<account_id>/<script_name>` |
| `cloudflare_workflow` | Workers Scripts Write | `<account_id>/<workflow_name>` |
<!-- table: end -->
