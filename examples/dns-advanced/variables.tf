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

variable "secondary_zone_id" {
  description = "Zone ID of a secondary zone that copies its records from your own primary servers."
  type        = string
}

variable "secondary_domain" {
  description = "Domain name of the secondary zone."
  type        = string
}

variable "primary_server_ip" {
  description = "Address of your DNS server that takes part in transfers."
  type        = string

  validation {
    condition     = can(cidrhost("${var.primary_server_ip}/32", 0))
    error_message = "primary_server_ip must be an IPv4 address."
  }
}

variable "upstream_resolver_ips" {
  description = "Your authoritative name servers that DNS Firewall protects."
  type        = set(string)
}

variable "tsig_secret" {
  description = "Shared TSIG secret, base64 encoded. Set it with TF_VAR_tsig_secret."
  type        = string
  sensitive   = true
}
