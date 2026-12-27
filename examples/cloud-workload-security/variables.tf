variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id))
    error_message = "account_id must be 32 lowercase hexadecimal characters."
  }
}

variable "enforce" {
  description = "Block requests that fail a check. Leave it off to log them first."
  type        = bool
  default     = false
}

variable "organization_id" {
  description = "Cloudflare organisation ID, for the tenant structure."
  type        = string
}

variable "proxy_password" {
  description = "Password that proxies sign in with. Set it with TF_VAR_proxy_password. It is stored in state."
  type        = string
  sensitive   = true
}
