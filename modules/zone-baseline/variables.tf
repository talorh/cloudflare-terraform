variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id)) && var.account_id != "00000000000000000000000000000000"
    error_message = "account_id must be your own account ID: 32 lowercase hexadecimal characters."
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

variable "settings" {
  description = "Zone settings to add to the baseline, or to change in it, by setting ID."
  type        = map(string)
  default     = {}
}

variable "hsts_max_age" {
  description = "How many seconds browsers must remember to use HTTPS only. Start with 86400, then move to 31536000. 0 turns it off."
  type        = number
  default     = 86400

  validation {
    condition     = var.hsts_max_age >= 0 && var.hsts_max_age <= 31536000
    error_message = "hsts_max_age must be between 0 and 31536000."
  }
}

variable "post_quantum_origin" {
  description = "Post-quantum key exchange between Cloudflare and your web server: prefer or require. With require, a server that can't do it answers with error 525, so test yours first."
  type        = string
  default     = "prefer"

  validation {
    condition     = contains(["prefer", "require"], var.post_quantum_origin)
    error_message = "post_quantum_origin must be prefer or require."
  }
}

variable "managed_rules" {
  description = "Cloudflare and OWASP managed rules: off, log or enforce. They need a Pro plan or higher, and log needs Enterprise. Start with log."
  type        = string
  default     = "off"

  validation {
    condition     = contains(["off", "log", "enforce"], var.managed_rules)
    error_message = "managed_rules must be off, log or enforce."
  }
}

variable "zone_hold" {
  description = "Stop anyone adding this domain to another Cloudflare account. Needs an Enterprise plan."
  type        = bool
  default     = false
}

variable "records" {
  description = "DNS records, keyed by a short name that stays the same. Proxied records use a TTL of 1, which means automatic."
  type = map(object({
    name     = string
    type     = string
    content  = string
    proxied  = optional(bool, false)
    ttl      = optional(number, 1)
    priority = optional(number)
    comment  = optional(string)
  }))
  default = {}

  validation {
    condition     = alltrue([for r in var.records : contains(["A", "AAAA", "CNAME", "MX", "NS", "TXT", "PTR"], r.type)])
    error_message = "records takes A, AAAA, CNAME, MX, NS, PTR and TXT. For CAA, SRV and others, see examples/dns."
  }

  validation {
    condition     = alltrue([for r in var.records : !r.proxied || contains(["A", "AAAA", "CNAME"], r.type)])
    error_message = "Only A, AAAA and CNAME records can be proxied."
  }
}
