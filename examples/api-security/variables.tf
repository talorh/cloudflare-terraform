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

variable "domain" {
  description = "Domain name of the zone, such as example.com."
  type        = string

  validation {
    condition     = can(regex("^([a-z0-9-]+\\.)+([a-z]{2,}|xn--[a-z0-9-]+)$", var.domain))
    error_message = "domain must be a lowercase domain name without a scheme or path."
  }
}

variable "jwt_public_key" {
  description = "Public key that signs your API tokens, from your identity provider's JWKS document."
  type = object({
    kid = string
    n   = string
    e   = string
  })
}

variable "require_valid_jwt" {
  description = "Block calls without a valid token. Leave it off until the logs look right."
  type        = bool
  default     = false
}

variable "scanner_api_token" {
  description = "Token the vulnerability scanner signs in with. Set it with TF_VAR_scanner_api_token."
  type        = string
  sensitive   = true
}
