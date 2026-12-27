# The same rules as tools/plan_check.py, for runs that HCP Terraform does itself. An approver can override one, and HCP
# Terraform records who did.
data "tfe_slug" "policies" {
  count = var.runs_in == "hcp" ? 1 : 0

  source_path = "${path.module}/policies"
}

resource "tfe_policy_set" "cloudflare" {
  count = var.runs_in == "hcp" ? 1 : 0

  name        = "cloudflare-guardrails"
  description = "Stops a run that removes something or weakens security, until an approver overrides it."
  kind        = "opa"
  global      = false
  overridable = true
  slug        = data.tfe_slug.policies[0]
}

resource "tfe_project_policy_set" "cloudflare" {
  for_each = var.runs_in == "hcp" ? var.accounts : {}

  project_id    = tfe_project.account[each.key].id
  policy_set_id = tfe_policy_set.cloudflare[0].id
}
