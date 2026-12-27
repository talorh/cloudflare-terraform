variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id)) && var.account_id != "00000000000000000000000000000000"
    error_message = "Put your own account ID in terraform.tfvars. It is 32 lowercase hexadecimal characters."
  }
}

variable "account_name" {
  description = "Name of the account, exactly as the dashboard shows it. A different name here renames the account."
  type        = string

  validation {
    condition     = trimspace(var.account_name) != "" && !startswith(var.account_name, "Example ")
    error_message = "Put the real name of your account in terraform.tfvars. Any other name would rename it."
  }
}

variable "members" {
  description = "People who can sign in, keyed by a short name that stays the same. Roles use the names in the dashboard."
  type = map(object({
    email = string
    roles = set(string)
  }))
  default = {}
}

variable "alert_emails" {
  description = "Team addresses that hear about attacks, expiring certificates and incidents."
  type        = set(string)
}

variable "audit_log_destination" {
  description = "Logpush destination for audit logs. It can hold a key, so set TF_VAR_audit_log_destination and never write it here."
  type        = string
  default     = null
  sensitive   = true
}
