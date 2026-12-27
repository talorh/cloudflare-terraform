# Trust between accounts

Lets one Zero Trust account accept the people and devices that another account in your organisation has checked.

**Plan:** Enterprise. Ask your account team whether your organisation has it.

## Before you apply

- Both accounts must be in the same Cloudflare organisation.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- This account then relies on the other one's checks. Agree on the same device and sign-in rules first.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_zero_trust_organization_trust_settings` | Access: Organizations, Identity Providers, and Groups Write | `<account_id>` |
<!-- table: end -->
