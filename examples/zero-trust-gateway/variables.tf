variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id))
    error_message = "account_id must be 32 lowercase hexadecimal characters."
  }
}

variable "office_network" {
  description = "Public address range of the office, for DNS filtering."
  type        = string
}

variable "office_proxy_ips" {
  description = "Public addresses allowed to use the proxy endpoint."
  type        = set(string)
}

variable "blocked_domains" {
  description = "Domains nobody may visit."
  type        = set(string)
}

variable "inspect_tls" {
  description = "Decrypt HTTPS so HTTP rules can read it. Install the certificate on every device first."
  type        = bool
  default     = false
}
