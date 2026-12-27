terraform {
  required_version = ">= 1.11, < 2.0"

  # The organisation comes from TF_CLOUD_ORGANIZATION.
  cloud {
    workspaces {
      name = "cloudflare-setup"
    }
  }

  required_providers {
    tfe = {
      source  = "hashicorp/tfe"
      version = "~> 0.84"
    }
  }
}
