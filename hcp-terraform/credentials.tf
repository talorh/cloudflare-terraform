# The token for each account, in a variable set that only that account's workspaces can use.
resource "tfe_variable_set" "account" {
  for_each = var.runs_in == "hcp" ? var.accounts : {}

  name              = "cloudflare-${each.key}"
  description       = "API token for the Cloudflare account ${each.key}."
  parent_project_id = tfe_project.account[each.key].id
}

resource "tfe_project_variable_set" "account" {
  for_each = tfe_variable_set.account

  project_id      = tfe_project.account[each.key].id
  variable_set_id = each.value.id
}

resource "tfe_variable" "cloudflare_api_token" {
  for_each = tfe_variable_set.account

  variable_set_id  = each.value.id
  key              = "CLOUDFLARE_API_TOKEN"
  category         = "env"
  sensitive        = true
  description      = "Set by the hcp-terraform folder. Terraform doesn't keep it in state."
  value_wo         = var.cloudflare_api_tokens[each.key]
  value_wo_version = var.token_version
}
