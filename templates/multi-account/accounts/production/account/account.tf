# Two-factor authentication, members, alerts, and audit logs to your own log store.
module "account" {
  source = "../../../../../modules/account-baseline"

  account_id            = var.account_id
  account_name          = var.account_name
  members               = var.members
  alert_emails          = var.alert_emails
  audit_log_destination = var.audit_log_destination
}

# The account already exists, so Terraform takes it over here. Without this, the first apply would try to create one.
import {
  to = module.account.cloudflare_account.this
  id = var.account_id
}
