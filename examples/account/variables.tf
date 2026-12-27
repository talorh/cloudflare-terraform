variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id))
    error_message = "account_id must be 32 lowercase hexadecimal characters."
  }
}

variable "account_name" {
  description = "Display name of the account."
  type        = string
}

variable "members" {
  description = "People to invite, keyed by a short name. Roles are the role names shown in the dashboard."
  type = map(object({
    email = string
    roles = set(string)
  }))

  validation {
    condition     = alltrue([for m in values(var.members) : can(regex("^[^@ ]+@[^@ ]+$", m.email))])
    error_message = "Every member needs a valid email address."
  }
}

variable "group_permission_ids" {
  description = "Permission group IDs for the network operators group. List them with: cf iam permission-groups list"
  type        = set(string)
}

variable "group_resource_ids" {
  description = "Resource group IDs the network operators group can reach. List them with: cf iam resource-groups list"
  type        = set(string)
}

variable "token_permission_ids" {
  description = "Permission group IDs for the read-only automation token. List them with: cf accounts tokens permission-groups list"
  type        = set(string)
}

variable "sso_domain" {
  description = "Email domain that must sign in to the dashboard through your identity provider."
  type        = string
}

variable "alert_email" {
  description = "Mailbox that receives account notifications."
  type        = string
}

variable "alert_webhook_url" {
  description = "HTTPS endpoint that receives account notifications."
  type        = string

  validation {
    condition     = startswith(var.alert_webhook_url, "https://")
    error_message = "alert_webhook_url must use https."
  }
}

variable "alert_webhook_secret" {
  description = "Secret sent with each webhook call. Set it with TF_VAR_alert_webhook_secret."
  type        = string
  sensitive   = true
}
