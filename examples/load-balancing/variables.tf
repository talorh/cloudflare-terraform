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

variable "data_centres" {
  description = "Origins in each data centre, keyed by a short name."
  type = map(object({
    address = string
    region  = string
  }))

  validation {
    condition     = length(setintersection(["sydney", "melbourne"], keys(var.data_centres))) == 2
    error_message = "This example expects data centres named sydney and melbourne."
  }
}

variable "alert_email" {
  description = "Mailbox told when a pool changes health."
  type        = string
}
