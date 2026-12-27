variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id))
    error_message = "account_id must be 32 lowercase hexadecimal characters."
  }
}

variable "payload_public_key" {
  description = "Public key that encrypts matched data in the logs."
  type        = string
}

variable "purview_entry_id" {
  description = "DLP entry for a Microsoft Purview label. Leave it null until the Microsoft integration has synced."
  type        = string
  default     = null
}
