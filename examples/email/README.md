# Email Routing and Email Sending

Forwards mail for your domain to a mailbox, and sends mail from Workers.

**Plan:** Workers Free and Workers Paid. [Email Sending](https://developers.cloudflare.com/email-service/) is in beta.

## Before you apply

- Check whether the domain already receives mail somewhere else. **This folder changes its MX records, so it moves the mail to Cloudflare.**

Then follow [how to run an example](../README.md#run-one).

## Good to know

- The owner of the mailbox has to click a link in an email before forwarding works.
- Send from a subdomain, so its reputation stays apart from your staff mail.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_email_routing_address` | Email Routing Addresses Write | `<account_id>/<destination_address_identifier>` |
| `cloudflare_email_routing_catch_all` | Email Routing Rules Write | `<zone_id>` |
| `cloudflare_email_routing_dns` | Zone Settings Write | `<zone_id>` |
| `cloudflare_email_routing_rule` | Email Routing Rules Write | `<zone_id>/<rule_identifier>` |
| `cloudflare_email_routing_settings` | Zone Settings Write | `<zone_id>` |
| `cloudflare_email_sending_subdomain` | Email Sending Write | `<zone_id>/<subdomain_id>` |
<!-- table: end -->
