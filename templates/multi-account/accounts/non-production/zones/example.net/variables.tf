variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id)) && var.account_id != "00000000000000000000000000000000"
    error_message = "Put your own account ID in terraform.tfvars. It is 32 lowercase hexadecimal characters."
  }
}

variable "domain" {
  description = "Domain name of the zone."
  type        = string
}

variable "managed_rules" {
  description = "Cloudflare and OWASP managed rules: off, log or enforce."
  type        = string
  default     = "log"
}

variable "blocked_countries" {
  description = "Two-letter codes of countries to block. Leave it empty to block none."
  type        = set(string)
  default     = []

  validation {
    condition     = alltrue([for c in var.blocked_countries : can(regex("^[A-Z]{2}$", c))])
    error_message = "Each country must be two capital letters, such as AU."
  }
}

variable "post_quantum_origin" {
  description = "Post-quantum key exchange between Cloudflare and your web server: prefer or require. Test the server before you require it."
  type        = string
  default     = "prefer"
}

variable "records" {
  description = "DNS records, keyed by a short name that stays the same."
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
}
