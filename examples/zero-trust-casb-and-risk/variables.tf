variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id))
    error_message = "account_id must be 32 lowercase hexadecimal characters."
  }
}

variable "aws_role" {
  description = "IAM role that CASB uses to read your AWS account."
  type        = object({ role_arn = string, external_id = string })
}

variable "okta_tenant_url" {
  description = "Okta tenant that receives risk scores."
  type        = string
}

variable "webhook_signing_secret" {
  description = "Key that signs webhook messages. Set it with TF_VAR_webhook_signing_secret. It is stored in state."
  type        = string
  sensitive   = true
}

variable "application_category" {
  description = "Category for the internal app. Null leaves the app out."
  type        = string
  default     = null
}
