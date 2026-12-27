variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id))
    error_message = "account_id must be 32 lowercase hexadecimal characters."
  }
}

variable "zone_id" {
  description = "Cloudflare zone ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.zone_id))
    error_message = "zone_id must be 32 lowercase hexadecimal characters."
  }
}

variable "account_rate_plan" {
  description = "Rate plan ID for the account-level add-on. Read current ones with: cf accounts subscriptions get"
  type        = string
}

variable "zone_rate_plan" {
  description = "Plan for the zone."
  type        = string

  validation {
    condition     = contains(["free", "pro", "business", "enterprise"], var.zone_rate_plan)
    error_message = "zone_rate_plan must be free, pro, business or enterprise."
  }
}
