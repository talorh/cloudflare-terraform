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

variable "office_ranges" {
  description = "Networks your staff work from."
  type        = set(string)

  validation {
    condition     = alltrue([for range in var.office_ranges : can(cidrhost(range, 0))])
    error_message = "Every office range must be in CIDR notation, such as 192.0.2.0/24."
  }
}

variable "managed_rules_action" {
  description = "Start with log. Move to default once the logs show no false positives."
  type        = string
  default     = "log"

  validation {
    condition     = contains(["log", "default"], var.managed_rules_action)
    error_message = "managed_rules_action must be log or default."
  }
}

variable "payload_public_key" {
  description = "Public key that encrypts logged payloads. The private key stays with your security team."
  type        = string
}
