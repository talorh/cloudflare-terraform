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

variable "logpush_destination" {
  description = "Where logs go, with any credentials the destination needs. Set it with TF_VAR_logpush_destination."
  type        = string
  sensitive   = true
}

variable "logpush_ownership_token" {
  description = "Token Cloudflare wrote to the destination to prove you own it. Set it with TF_VAR_logpush_ownership_token."
  type        = string
  sensitive   = true
}

variable "create_jobs" {
  description = "Create the log jobs. Leave it off for the first apply, which only sends the ownership token."
  type        = bool
  default     = false
}
