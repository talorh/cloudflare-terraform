# State can hold secrets. When HCP Terraform does the runs, nobody needs to read it. When your pipeline does them, its plan
# team has to read the state and its apply team has to write it, so keep people out of those two teams.
data "tfe_team" "this" {
  for_each = toset(flatten([for a in var.accounts : [a.proposers, a.approvers]]))

  name = each.key
}

resource "tfe_team_project_access" "proposers" {
  for_each = var.accounts

  project_id = tfe_project.account[each.key].id
  team_id    = data.tfe_team.this[each.value.proposers].id
  access     = "custom"

  project_access {
    settings = "read"
    teams    = "none"
  }

  workspace_access {
    runs           = "plan"
    variables      = "none"
    state_versions = var.runs_in == "hcp" ? "none" : "read"
    sentinel_mocks = "none"
  }
}

resource "tfe_team_project_access" "approvers" {
  for_each = var.accounts

  project_id = tfe_project.account[each.key].id
  team_id    = data.tfe_team.this[each.value.approvers].id
  access     = "custom"

  project_access {
    settings = "read"
    teams    = "none"
  }

  workspace_access {
    runs             = "apply"
    variables        = "none"
    state_versions   = var.runs_in == "hcp" ? "read-outputs" : "write"
    sentinel_mocks   = "none"
    locking          = true
    policy_overrides = true
  }
}
