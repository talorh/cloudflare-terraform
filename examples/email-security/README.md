# Email security

Blocks phishing before it reaches staff, and protects the people attackers pretend to be.

**Plan:** Email security is a paid product. Ask your account team.

## Before you apply

- Set the product up in the dashboard first, and confirm that mail flows.
- List the executives and finance staff that attackers are most likely to impersonate.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- Mail that matches an allow policy skips checks, so keep that list short and review it.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_email_security_allow_policy` | Cloud Email Security: Write | `<account_id>/<policy_id>` |
| `cloudflare_email_security_block_sender` | Cloud Email Security: Write | `<account_id>/<pattern_id>` |
| `cloudflare_email_security_domain` | Cloud Email Security: Write | `<account_id>/<domain_id>` |
| `cloudflare_email_security_impersonation_registry` | Cloud Email Security: Write | `<account_id>/<impersonation_registry_id>` |
| `cloudflare_email_security_trusted_domains` | Cloud Email Security: Write | `<account_id>/<trusted_domain_id>` |
<!-- table: end -->
