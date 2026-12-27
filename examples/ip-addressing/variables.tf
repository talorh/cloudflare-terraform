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

variable "prefix" {
  description = "Your own IP prefix that Cloudflare announces."
  type        = string

  validation {
    condition     = can(cidrhost(var.prefix, 0))
    error_message = "prefix must be in CIDR notation."
  }
}

variable "prefix_asn" {
  description = "AS number that announces the prefix."
  type        = number
}

variable "region_key" {
  description = "Region that decrypts and handles the traffic. List them with: cf dls regions list"
  type        = string
  default     = "eu"
}
