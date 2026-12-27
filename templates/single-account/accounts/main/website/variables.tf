variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id)) && var.account_id != "00000000000000000000000000000000"
    error_message = "Put your own account ID in terraform.tfvars. It is 32 lowercase hexadecimal characters."
  }
}

variable "domain" {
  description = "Your domain name, such as example.com."
  type        = string
}

variable "managed_rules" {
  description = "Cloudflare's managed WAF rules: off, log or enforce. They need a Pro plan or higher, and log needs Enterprise."
  type        = string
  default     = "off"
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
