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

variable "origin_csr" {
  description = "Certificate signing request (PEM) for the origin certificate. Keep its private key on the origin."
  type        = string
}

variable "custom_certificate" {
  description = "Your own certificate (PEM), signed from the CSR this folder creates."
  type        = string
}

variable "keyless_certificate" {
  description = "Certificate (PEM) whose private key stays on your key server."
  type        = string
}

variable "origin_ca_certificate" {
  description = "Private CA certificate (PEM) that signs your origin certificates."
  type        = string
}

variable "alert_email" {
  description = "Mailbox told when a certificate is issued for the domain."
  type        = string
}
