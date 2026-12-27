# Checks API calls to Cloudflare, AWS and Google Cloud before they run, including calls from Terraform.
resource "cloudflare_zero_trust_cws_workload" "cloudflare_api" {
  account_id  = var.account_id
  name        = "cloudflare-api"
  description = "Every call to the Cloudflare API"
  filter      = "application.name == \"Cloudflare\""
}

resource "cloudflare_zero_trust_cws_policy" "r2_read_only" {
  account_id  = var.account_id
  name        = "r2-read-only"
  description = "R2 can be read but not changed"
  filter      = "application.name == \"Cloudflare\" and application.service == \"r2\""
  entrypoint  = "valid"
  rego_source = file("${path.module}/rego/r2-read-only.rego")
}

resource "cloudflare_zero_trust_cws_policy_set" "guardrails" {
  account_id           = var.account_id
  name                 = "guardrails"
  description          = "Checks for every workload"
  include_workload_ids = [cloudflare_zero_trust_cws_workload.cloudflare_api.id]

  policies = [{
    policy_id = cloudflare_zero_trust_cws_policy.r2_read_only.id
    enforce   = var.enforce
  }]
}

# Shared Rego and data that policies can import.
resource "cloudflare_zero_trust_cws_rego_module" "helpers" {
  account_id  = var.account_id
  name        = "helpers"
  rego_source = file("${path.module}/rego/helpers.rego")
}

resource "cloudflare_zero_trust_cws_rego_metadata" "owners" {
  account_id  = var.account_id
  name        = "owners"
  import_path = "metadata.owners"
  data        = jsonencode({ platform = "platform@example.com" })
}
