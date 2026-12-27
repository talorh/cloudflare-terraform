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

variable "ai_search_api_key" {
  description = "API token secret that AI Search reads R2 with. Set it with TF_VAR_ai_search_api_key."
  type        = string
  sensitive   = true
}

variable "ai_search_api_key_id" {
  description = "ID of that API token."
  type        = string
}

variable "wallet_address" {
  description = "Wallet that receives payments from AI agents."
  type        = string
}
