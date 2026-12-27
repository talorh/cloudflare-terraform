# Pages

Builds a website from GitHub, and puts it on your domain.

**Plan:** All plans.

## Before you apply

- Install the Cloudflare GitHub app on the repository first.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- For a new site, use [Workers static assets](https://developers.cloudflare.com/workers/static-assets/). This folder is for sites that are already on Pages.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_dns_record` | DNS Write | `<zone_id>/<dns_record_id>` |
| `cloudflare_pages_domain` | Pages Write | `<account_id>/<project_name>/<domain_name>` |
| `cloudflare_pages_project` | Pages Write | `<account_id>/<project_name>` |
<!-- table: end -->
