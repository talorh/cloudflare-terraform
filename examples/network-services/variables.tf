variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id))
    error_message = "account_id must be 32 lowercase hexadecimal characters."
  }
}

variable "cloudflare_endpoint" {
  description = "Anycast address Cloudflare gave you for tunnels."
  type        = string
}

variable "customer_endpoint" {
  description = "Public address of your router."
  type        = string
}

variable "customer_asn" {
  description = "AS number of your router, for BGP over the tunnel."
  type        = number
  default     = 65010
}

variable "protected_prefix" {
  description = "Public prefix that Magic Transit protects."
  type        = string
}

variable "connector_serial" {
  description = "Serial number of the Cloudflare One Appliance."
  type        = string
}

variable "on_ramp_type" {
  description = "Tunnel type that carries the static route: ipsec or gre. GRE doesn't encrypt."
  type        = string
  default     = "ipsec"

  validation {
    condition     = contains(["ipsec", "gre"], var.on_ramp_type)
    error_message = "on_ramp_type must be ipsec or gre."
  }
}

variable "ipsec_psk" {
  description = "Pre-shared key for the IPsec tunnel. Set it with TF_VAR_ipsec_psk. It is stored in state."
  type        = string
  sensitive   = true
}
