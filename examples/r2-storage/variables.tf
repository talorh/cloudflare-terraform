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

variable "sippy_source" {
  description = "Existing S3 bucket to copy from as files are asked for."
  type = object({
    bucket        = string
    region        = string
    access_key_id = string
  })
}

variable "r2_access_key_id" {
  description = "R2 access key ID that Sippy and Pipelines write with."
  type        = string
}

variable "sippy_source_secret" {
  description = "Secret key for the S3 bucket. Set it with TF_VAR_sippy_source_secret."
  type        = string
  sensitive   = true
}

variable "r2_secret_access_key" {
  description = "R2 secret access key. Set it with TF_VAR_r2_secret_access_key."
  type        = string
  sensitive   = true
}

variable "catalog_token" {
  description = "API token the data catalog uses for upkeep. Set it with TF_VAR_catalog_token."
  type        = string
  sensitive   = true
}
