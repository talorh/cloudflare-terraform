# Worker releases and platforms

Releases a Worker in steps, adds feature flags, runs code your customers write, and reaches private services.

**Plan:** Workers Free or Paid. Workers for Platforms is a separate subscription, and Workers VPC is in beta.

## Before you apply

- Create the tunnel in [zero-trust-networks](../zero-trust-networks/README.md) first, for the private service.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- To release in steps, list two versions with percentages that add up to 100.
- To go back, put the old version at 100 and apply.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_connectivity_directory_service` | Connectivity Directory Admin | `<account_id>/<service_id>` |
| `cloudflare_flagship_app` | Flagship Write | `<account_id>/<app_id>` |
| `cloudflare_flagship_flag` | Flagship Write | `<account_id>/<app_id>/<flag_key>` |
| `cloudflare_worker` | Workers Scripts Write | `<account_id>/<worker_id>` |
| `cloudflare_worker_version` | Workers Scripts Write | `<account_id>/<worker_id>/<version_id>` |
| `cloudflare_workers_deployment` | Workers Scripts Write | `<account_id>/<script_name>/<deployment_id>` |
| `cloudflare_workers_for_platforms_dispatch_namespace` | Workers Scripts Write | `<account_id>/<dispatch_namespace>` |
<!-- table: end -->
