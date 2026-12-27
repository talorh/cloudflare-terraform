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

variable "client_ca_certificate" {
  description = "CA certificate (PEM) that signs your clients' certificates."
  type        = string
}

variable "client_csr" {
  description = "Certificate signing request (PEM) for a client certificate signed by Cloudflare's CA."
  type        = string
}

variable "origin_pull_certificate" {
  description = "Certificate (PEM) that Cloudflare shows to your origin."
  type        = string
}

variable "origin_pull_private_key" {
  description = "Private key (PEM) for origin_pull_certificate. Set it with TF_VAR_origin_pull_private_key. It is stored in state."
  type        = string
  sensitive   = true
}
