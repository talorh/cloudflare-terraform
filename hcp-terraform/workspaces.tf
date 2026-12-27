locals {
  # Every folder with a backend.tf is a stack, and gets a workspace of its own. The names match those in backend.tf.
  folders = [for file in fileset("${path.module}/..", "accounts/**/backend.tf") : dirname(file) if !strcontains(file, ".terraform")]

  stacks = {
    for folder in local.folders : folder => {
      account = split("/", folder)[1]
      name    = "cloudflare-${replace(trimprefix(folder, "accounts/"), "/[^a-z0-9]+/", "-")}"
    }
  }
}

resource "tfe_project" "account" {
  for_each = var.accounts

  name        = "cloudflare-${each.key}"
  description = "The Cloudflare account in accounts/${each.key}."

  lifecycle {
    precondition {
      condition     = contains([for stack in local.stacks : stack.account], each.key)
      error_message = "There are no stacks in accounts/${each.key}. Check the name, and that the cloudflare-setup workspace uses Local execution, or it can't see that folder."
    }
  }
}

resource "tfe_workspace" "stack" {
  for_each = local.stacks

  name              = each.value.name
  description       = "Cloudflare: ${each.key}"
  project_id        = tfe_project.account[each.value.account].id
  terraform_version = var.terraform_version
  working_directory = each.key

  # A person approves every apply.
  auto_apply             = false
  auto_apply_run_trigger = false
  allow_destroy_plan     = false

  # Start a run when the stack or a shared module changes.
  trigger_patterns = var.runs_in == "hcp" ? ["${each.key}/**/*", "modules/**/*"] : null
  queue_all_runs   = false

  dynamic "vcs_repo" { # Only one, and only when HCP Terraform does the runs.
    for_each = var.runs_in == "hcp" ? [var.repository] : []

    content {
      identifier                 = vcs_repo.value.identifier
      branch                     = vcs_repo.value.branch
      github_app_installation_id = vcs_repo.value.github_app_installation_id
      oauth_token_id             = vcs_repo.value.oauth_token_id
    }
  }

  lifecycle {
    # The workspace holds the state.
    prevent_destroy = true
  }
}

resource "tfe_workspace_settings" "stack" {
  for_each = local.stacks

  workspace_id        = tfe_workspace.stack[each.key].id
  execution_mode      = var.runs_in == "hcp" ? "remote" : "local"
  assessments_enabled = var.check_drift

  # No other workspace can read this state.
  global_remote_state = false
}
