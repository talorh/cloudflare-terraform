# account-baseline

What every account should have: two-factor authentication for all members, members with named roles, alerts and audit logs
sent to your own storage.

```hcl
module "account" {
  source = "../../../modules/account-baseline" # from accounts/<account>/<stack>

  account_id   = var.account_id
  account_name = "Example production"
  alert_emails = ["cloudflare-alerts@example.com"]

  members = {
    auditor = { email = "auditor@example.com", roles = ["Administrator Read Only"] }
  }
}

# The account already exists, so Terraform takes it over.
import {
  to = module.account.cloudflare_account.this
  id = var.account_id
}
```

## What it sets

| Part | What it does |
|---|---|
| Two-factor authentication | Every member must use it |
| Members | One for each entry in `members`. Roles use the names in the dashboard |
| Alerts | Email for HTTP DDoS attacks, certificate problems, an origin that can't be reached and Cloudflare incidents |
| Audit logs | A Logpush job to your own storage, when `audit_log_destination` is set |

`variables.tf` describes every input, and `outputs.tf` every output.

## Before you use it

- **Check that every member already has two-factor authentication.** Once it's compulsory, anyone without it is locked out
  until they set it up.
- **`account_name` must be the name the account has now.** Another name renames the account.
- Keep the `import` block. Without it, Terraform tries to create a new account.
- Start with `members` empty. Terraform then leaves the people who are already there alone. Someone who is already a
  member has to be imported before you add them here, and [discover](../../discover/README.md) writes that import block.
- A member you add gets an invitation by email. A member you take out loses access as soon as it's applied.
- The audit log destination can hold a key. Set it with `TF_VAR_audit_log_destination`, and never write it in a file.
- At most four members can be Super Administrators. Change that with `max_super_administrators`.
