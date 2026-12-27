mock_provider "cloudflare" {}

variables {
  account_id  = "0123456789abcdef0123456789abcdef"
  bucket_name = "example-terraform-state"
}

run "keeps_state_and_a_locked_backup" {
  command = apply

  assert {
    condition     = output.buckets == ["example-terraform-state", "example-terraform-state-backup"]
    error_message = "The backup bucket must be named after the state bucket, as state_backup.py expects."
  }

  assert {
    condition     = cloudflare_r2_bucket_lock.backup.rules[0].condition.max_age_seconds == 90 * 86400
    error_message = "Backups must be locked for 90 days unless you say otherwise."
  }

  assert {
    condition     = strcontains(output.backend_hcl, "https://0123456789abcdef0123456789abcdef.r2.cloudflarestorage.com")
    error_message = "The backend must point at the account's own R2 address."
  }

  assert {
    condition     = strcontains(output.backend_hcl, "use_lockfile                = true")
    error_message = "State locking must stay on."
  }
}

run "uses_the_address_of_the_jurisdiction" {
  command = apply

  variables {
    jurisdiction = "eu"
  }

  assert {
    condition     = strcontains(output.backend_hcl, "https://0123456789abcdef0123456789abcdef.eu.r2.cloudflarestorage.com")
    error_message = "A bucket kept in the EU has its own address."
  }
}

run "refuses_the_placeholder_account" {
  command = plan

  variables {
    account_id = "00000000000000000000000000000000"
  }

  expect_failures = [var.account_id]
}

run "refuses_to_delete_backups_while_locked" {
  command = plan

  variables {
    backup_keep_days = 30
  }

  expect_failures = [var.backup_keep_days]
}

run "refuses_an_unknown_jurisdiction" {
  command = plan

  variables {
    jurisdiction = "mars"
  }

  expect_failures = [var.jurisdiction]
}
