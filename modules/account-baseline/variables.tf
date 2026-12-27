variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id)) && var.account_id != "00000000000000000000000000000000"
    error_message = "account_id must be your own account ID: 32 lowercase hexadecimal characters."
  }
}

variable "account_name" {
  description = "Name of the account, as the dashboard shows it."
  type        = string
}

variable "members" {
  description = "People who can sign in, keyed by a short name that stays the same. Roles use the names in the dashboard."
  type = map(object({
    email = string
    roles = set(string)
  }))
  default = {}

  validation {
    condition     = alltrue([for m in var.members : can(regex("^[^@\\s]+@[^@\\s]+$", m.email)) && length(m.roles) > 0])
    error_message = "Every member needs an email address and at least one role."
  }

  validation {
    condition = var.max_super_administrators >= length([
      for m in var.members : m if contains(m.roles, "Super Administrator - All Privileges")
    ])
    error_message = "There are more Super Administrators than max_super_administrators allows."
  }
}

variable "max_super_administrators" {
  description = "The most members that may be Super Administrators."
  type        = number
  default     = 4
}

variable "alert_emails" {
  description = "Addresses that hear about attacks, expiring certificates and origin problems. Use a team address."
  type        = set(string)

  validation {
    condition     = length(var.alert_emails) > 0
    error_message = "Give at least one address, or nobody hears about a problem."
  }
}

variable "audit_log_destination" {
  description = "Where to send audit logs, as a Logpush destination. It can hold a key, so set it from the environment. Null or empty sends nothing."
  type        = string
  default     = null
  sensitive   = true
}
