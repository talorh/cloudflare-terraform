# Load balancing

Sends visitors to a healthy data centre, and moves them when one fails.

**Plan:** A paid add-on. Monitor groups need Enterprise.

## Before you apply

- Give each origin a health check page that tests what matters, such as the database, and answers quickly.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- Allow [Cloudflare's addresses](https://www.cloudflare.com/ips/) on your origin, or every health check fails.
- Create the DNS record for a health check's address first. Cloudflare looks it up straight away, and refuses a name that has no public address.
- Test a failover before you depend on it. Turn one pool off and watch the traffic move.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_healthcheck` | Health Checks Write | `<zone_id>/<healthcheck_id>` |
| `cloudflare_load_balancer` | Load Balancers Write | `<zone_id>/<load_balancer_id>` |
| `cloudflare_load_balancer_monitor` | Load Balancing: Monitors and Pools Write | `<account_id>/<monitor_id>` |
| `cloudflare_load_balancer_monitor_group` | Load Balancing: Monitors and Pools Write | `<account_id>/<monitor_group_id>` |
| `cloudflare_load_balancer_pool` | Load Balancing: Monitors and Pools Write | `<account_id>/<pool_id>` |
| `cloudflare_notification_policy` | Notifications Write | `<account_id>/<policy_id>` |
<!-- table: end -->
