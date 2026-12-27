variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id))
    error_message = "account_id must be 32 lowercase hexadecimal characters."
  }
}

variable "private_api_tunnel_id" {
  description = "ID of the Cloudflare Tunnel that reaches the private API."
  type        = string
}
