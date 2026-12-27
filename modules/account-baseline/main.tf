resource "cloudflare_account" "this" {
  name = var.account_name

  settings = {
    enforce_twofactor = true
  }

  lifecycle {
    prevent_destroy = true
  }
}

# What the dashboard calls a role is a permission group here. Some names exist twice: once for the whole account, and once
# for a single object. Keep the first kind.
data "cloudflare_account_permission_groups" "all" {
  account_id = var.account_id
}

data "cloudflare_resource_groups" "whole_account" {
  account_id = var.account_id
  name       = "com.cloudflare.api.account.${var.account_id}"
}

locals {
  role_ids = {
    for role in coalesce(data.cloudflare_account_permission_groups.all.result, []) : role.name => role.id
    if startswith(role.meta.scopes, "com.cloudflare.api.account")
  }
}

resource "cloudflare_account_member" "this" {
  for_each = var.members

  account_id = var.account_id
  email      = each.value.email

  policies = [{
    access            = "allow"
    permission_groups = [for role in each.value.roles : { id = local.role_ids[role] }]
    resource_groups   = [{ id = data.cloudflare_resource_groups.whole_account.result[0].id }]
  }]

  lifecycle {
    precondition {
      condition     = length(setsubtract(each.value.roles, keys(local.role_ids))) == 0
      error_message = "This account has no role called ${join(" or ", setsubtract(each.value.roles, keys(local.role_ids)))}. Copy the name from the Roles list in the dashboard."
    }
  }
}

locals {
  alerts = {
    dos_attack_l7                        = "HTTP DDoS attack"
    universal_ssl_event_type             = "Universal SSL certificate problem"
    dedicated_ssl_certificate_event_type = "Advanced certificate problem"
    real_origin_monitoring               = "Origin can't be reached"
    incident_alert                       = "Cloudflare incident"
  }
}

resource "cloudflare_notification_policy" "this" {
  for_each = local.alerts

  account_id = var.account_id
  name       = each.value
  alert_type = each.key
  enabled    = true

  mechanisms = {
    email = [for address in var.alert_emails : { id = address }]
  }
}

# Every change to the account, whoever made it and however, goes to your own log store.
resource "cloudflare_logpush_job" "audit_logs" {
  count = nonsensitive(try(length(var.audit_log_destination), 0) > 0) ? 1 : 0

  account_id       = var.account_id
  name             = "audit-logs"
  dataset          = "audit_logs_v2"
  destination_conf = var.audit_log_destination
  enabled          = true
}
