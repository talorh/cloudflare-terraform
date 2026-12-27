variable "organization" {
  description = "Your HCP Terraform organisation. Use the same value as TF_CLOUD_ORGANIZATION."
  type        = string
}

variable "accounts" {
  description = "The folders under accounts/, and the HCP Terraform teams that may propose and approve changes to each one."
  type = map(object({
    proposers = string
    approvers = string
  }))

  validation {
    condition     = alltrue([for a in var.accounts : a.proposers != a.approvers])
    error_message = "The people who propose a change and the people who approve it must be different teams."
  }
}

variable "runs_in" {
  description = "Where Terraform runs: hcp (HCP Terraform runs it) or pipeline (your CI system runs it, and HCP Terraform keeps the state)."
  type        = string
  default     = "hcp"

  validation {
    condition     = contains(["hcp", "pipeline"], var.runs_in)
    error_message = "runs_in must be hcp or pipeline."
  }
}

variable "repository" {
  description = "The Git repository that starts runs, for runs_in = hcp. Give the connection as either a GitHub App installation or an OAuth token ID."
  type = object({
    identifier                 = string
    branch                     = optional(string, "main")
    github_app_installation_id = optional(string)
    oauth_token_id             = optional(string)
  })
  default = null

  validation {
    condition = var.repository == null ? true : (
      (var.repository.github_app_installation_id == null) != (var.repository.oauth_token_id == null)
    )
    error_message = "Set exactly one of github_app_installation_id and oauth_token_id."
  }

  validation {
    condition     = var.runs_in == "pipeline" || var.repository != null
    error_message = "runs_in = hcp needs a repository."
  }
}

variable "terraform_version" {
  description = "The Terraform version HCP Terraform runs. Keep it the same as in tools/install_tools.py."
  type        = string
  default     = "1.17.3"
}

variable "check_drift" {
  description = "Have HCP Terraform look for changes made outside Terraform. Needs an edition with health assessments."
  type        = bool
  default     = false
}

variable "cloudflare_api_tokens" {
  description = "One API token for each account, for runs_in = hcp. Set it from the environment. Terraform passes it on and never stores it."
  type        = map(string)
  default     = {}
  sensitive   = true
  ephemeral   = true
}

variable "token_version" {
  description = "Add 1 when you change a token, so that Terraform sends the new one."
  type        = number
  default     = 1
}
