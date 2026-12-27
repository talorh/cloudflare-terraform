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

resource "cloudflare_account_member" "people" {
  for_each = var.members

  account_id = var.account_id
  email      = each.value.email

  policies = [{
    access            = "allow"
    permission_groups = [for role in each.value.roles : { id = local.role_ids[role] }]
    resource_groups   = [{ id = data.cloudflare_resource_groups.whole_account.result[0].id }]
  }]
}

# Give access to a group, not to each person. One change then covers the whole team.
resource "cloudflare_user_group" "network_operators" {
  account_id = var.account_id
  name       = "Network operators"

  policies = [{
    access            = "allow"
    permission_groups = [for id in var.group_permission_ids : { id = id }]
    resource_groups   = [for id in var.group_resource_ids : { id = id }]
  }]
}

resource "cloudflare_user_group_members" "network_operators" {
  account_id    = var.account_id
  user_group_id = cloudflare_user_group.network_operators.id
  members       = [for member in cloudflare_account_member.people : { id = member.id }]
}

# Dashboard sign-in through your identity provider. Verify the domain before you set enabled = true.
resource "cloudflare_sso_connector" "dashboard" {
  account_id         = var.account_id
  email_domain       = var.sso_domain
  begin_verification = true
  enabled            = false
}
