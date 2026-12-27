variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id))
    error_message = "account_id must be 32 lowercase hexadecimal characters."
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

variable "mail_host" {
  description = "Mail server that Email Security delivers clean mail to."
  type        = string
}

variable "upstream_mail_ranges" {
  description = "Networks allowed to send mail to Email Security."
  type        = set(string)
}

variable "protected_people" {
  description = "People attackers are likely to impersonate, keyed by a short name."
  type        = map(object({ name = string, email = string }))
}
