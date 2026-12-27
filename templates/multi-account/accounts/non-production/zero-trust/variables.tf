variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id)) && var.account_id != "00000000000000000000000000000000"
    error_message = "Put your own account ID in terraform.tfvars. It is 32 lowercase hexadecimal characters."
  }
}

variable "staff_domain" {
  description = "Email domain of your staff."
  type        = string
}

variable "session_duration" {
  description = "How long a sign-in lasts before people sign in again."
  type        = string
  default     = "8h"

  validation {
    condition     = can(regex("^([1-9]|1[0-2])h$", var.session_duration))
    error_message = "session_duration must be between 1h and 12h."
  }
}
