variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id))
    error_message = "account_id must be 32 lowercase hexadecimal characters."
  }
}

variable "organization_name" {
  description = "Name of the Cloudflare Organization."
  type        = string
}

variable "business_details" {
  description = "Contact details held on the organization profile."
  type = object({
    name    = string
    email   = string
    phone   = string
    address = string
  })
}

variable "recipient_account_ids" {
  description = "Accounts that receive the shared WAF ruleset, keyed by a short name."
  type        = map(string)

  validation {
    condition     = alltrue([for id in values(var.recipient_account_ids) : can(regex("^[0-9a-f]{32}$", id))])
    error_message = "Every recipient must be a 32-character account ID."
  }
}
