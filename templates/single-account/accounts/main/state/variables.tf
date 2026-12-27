variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id)) && var.account_id != "00000000000000000000000000000000"
    error_message = "Put your own account ID in terraform.tfvars. It is 32 lowercase hexadecimal characters."
  }
}

variable "bucket_name" {
  description = "Name of the bucket that holds this account's Terraform state."
  type        = string
}

variable "jurisdiction" {
  description = "Where the state must stay: default (no limit), eu, fedramp or us. It can't be changed later."
  type        = string
  default     = "default"
}
