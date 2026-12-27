# Cloudflare for SaaS

Lets your customers use their own domain with your service.

**Plan:** All plans, with [some features on Enterprise only](https://developers.cloudflare.com/cloudflare-for-platforms/cloudflare-for-saas/plans/).

## Before you apply

- Have your fallback origin working before you add a customer.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- Each customer has to add the DNS records in the outputs. The certificate waits until they do.
- With hundreds of customers, let your application call the API. Terraform slows down with that many.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_custom_hostname` | SSL and Certificates Write | `<zone_id>/<custom_hostname_id>` |
| `cloudflare_custom_hostname_fallback_origin` | SSL and Certificates Write | `<zone_id>` |
| `cloudflare_dns_record` | DNS Write | `<zone_id>/<dns_record_id>` |
<!-- table: end -->
