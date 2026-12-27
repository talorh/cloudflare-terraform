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

variable "office_beacon" {
  description = "TLS server that only answers inside the office, so devices know they are there."
  type        = object({ address = string, sha256 = string })
}

variable "crowdstrike" {
  description = "CrowdStrike API client that reads device scores."
  type        = object({ api_url = string, client_id = string, customer_id = string })
}

variable "client_version" {
  description = "Cloudflare One Client version for the first group of devices."
  type        = string
}

variable "crowdstrike_client_secret" {
  description = "CrowdStrike client secret. Set it with TF_VAR_crowdstrike_client_secret. It is stored in state."
  type        = string
  sensitive   = true
}
