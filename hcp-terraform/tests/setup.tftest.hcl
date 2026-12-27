# Plans against a mock provider, so no organisation or token is needed.
mock_provider "tfe" {}

variables {
  organization = "example-org"
  accounts = {
    main           = { proposers = "network-engineers", approvers = "platform-leads" }
    production     = { proposers = "network-engineers", approvers = "platform-leads" }
    non-production = { proposers = "network-engineers", approvers = "platform-leads" }
  }
  repository            = { identifier = "example-org/cloudflare", github_app_installation_id = "ghain-ExampleExample" }
  cloudflare_api_tokens = { main = "test-only", production = "test-only", non-production = "test-only" }
}

run "asks_for_approval_everywhere" {
  command = plan

  assert {
    condition     = alltrue([for w in tfe_workspace.stack : !w.auto_apply && !w.allow_destroy_plan])
    error_message = "No workspace may apply or destroy by itself."
  }

  assert {
    condition     = alltrue([for s in tfe_workspace_settings.stack : s.execution_mode == "remote" && !s.global_remote_state])
    error_message = "HCP Terraform must do the runs, and must keep each state private."
  }

  assert {
    condition     = length(tfe_policy_set.cloudflare) == 1
    error_message = "The guardrails must be on."
  }
}

run "keeps_only_the_state_when_a_pipeline_runs_terraform" {
  command = plan

  variables {
    runs_in    = "pipeline"
    repository = null
  }

  assert {
    condition     = alltrue([for s in tfe_workspace_settings.stack : s.execution_mode == "local"])
    error_message = "The pipeline must do the runs."
  }

  assert {
    condition     = alltrue([for t in tfe_team_project_access.proposers : t.workspace_access[0].state_versions == "read"])
    error_message = "The plan team must be able to read the state, and no more."
  }

  assert {
    condition     = length(tfe_variable.cloudflare_api_token) == 0
    error_message = "HCP Terraform doesn't need the Cloudflare token when it doesn't do the runs."
  }
}

run "refuses_an_account_without_stacks" {
  command = plan

  variables {
    accounts = { typo = { proposers = "network-engineers", approvers = "platform-leads" } }
  }

  expect_failures = [tfe_project.account]
}

run "refuses_people_approving_their_own_changes" {
  command = plan

  variables {
    accounts = { main = { proposers = "everyone", approvers = "everyone" } }
  }

  expect_failures = [var.accounts]
}

run "refuses_hcp_runs_without_a_repository" {
  command = plan

  variables {
    repository = null
  }

  expect_failures = [var.repository]
}

run "refuses_an_unknown_place_to_run" {
  command = plan

  variables {
    runs_in = "laptop"
  }

  expect_failures = [var.runs_in]
}
