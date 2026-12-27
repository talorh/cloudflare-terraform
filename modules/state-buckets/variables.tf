variable "account_id" {
  description = "Cloudflare account ID."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id)) && var.account_id != "00000000000000000000000000000000"
    error_message = "account_id must be your own account ID: 32 lowercase hexadecimal characters."
  }
}

variable "bucket_name" {
  description = "Name of the bucket that holds Terraform state. The backup bucket gets the same name with -backup added."
  type        = string

  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{1,54}[a-z0-9]$", var.bucket_name))
    error_message = "bucket_name must be 3 to 56 lowercase letters, digits and hyphens."
  }
}

variable "jurisdiction" {
  description = "Where the data must stay: default (no limit), eu, fedramp or us. It can't be changed later."
  type        = string
  default     = "default"

  validation {
    condition     = contains(["default", "eu", "fedramp", "us"], var.jurisdiction)
    error_message = "jurisdiction must be default, eu, fedramp or us."
  }
}

variable "backup_lock_days" {
  description = "How many days an R2 key can't change or delete a backup."
  type        = number
  default     = 90

  validation {
    condition     = var.backup_lock_days >= 7 && floor(var.backup_lock_days) == var.backup_lock_days
    error_message = "backup_lock_days must be a whole number of at least 7."
  }
}

variable "backup_keep_days" {
  description = "How long to keep a backup before R2 deletes it."
  type        = number
  default     = 400

  validation {
    condition     = var.backup_keep_days > var.backup_lock_days
    error_message = "backup_keep_days must be longer than backup_lock_days."
  }
}
