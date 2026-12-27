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

variable "database" {
  description = "Existing PostgreSQL database that Hyperdrive connects to."
  type = object({
    host = string
    name = string
    user = string
  })
}

variable "database_password" {
  description = "Database password. Set it with TF_VAR_database_password. It is stored in state."
  type        = string
  sensitive   = true
}

variable "payment_api_key" {
  description = "Value for the secrets store. Set it with TF_VAR_payment_api_key. It is stored in state."
  type        = string
  sensitive   = true
}
