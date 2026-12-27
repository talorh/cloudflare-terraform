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

variable "team_domain" {
  description = "Team domain, such as example.cloudflareaccess.com."
  type        = string
}

variable "entra" {
  description = "Microsoft Entra ID application that people sign in through."
  type        = object({ client_id = string, directory_id = string })
}

variable "staff_group_id" {
  description = "Object ID of the Entra ID group for all staff."
  type        = string
}

variable "client_ca_certificate" {
  description = "CA certificate in PEM format that signs your device certificates."
  type        = string
}

variable "entra_client_secret" {
  description = "Client secret of the Entra ID application. Set it with TF_VAR_entra_client_secret. It is stored in state."
  type        = string
  sensitive   = true
}
