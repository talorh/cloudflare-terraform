variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id))
    error_message = "account_id must be 32 lowercase hexadecimal characters."
  }
}

variable "trusted_account_ids" {
  description = "Accounts in the same organisation whose device and identity checks this account accepts."
  type        = set(string)
}
