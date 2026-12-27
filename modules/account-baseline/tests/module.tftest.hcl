# Terraform can't mock a list of roles, so the lookup from role name to ID only runs against a real account.
mock_provider "cloudflare" {}

variables {
  account_id   = "0123456789abcdef0123456789abcdef"
  account_name = "Example production"
  alert_emails = ["cloudflare-alerts@example.com"]
}

run "requires_two_factor_authentication" {
  command = plan

  assert {
    condition     = cloudflare_account.this.settings.enforce_twofactor
    error_message = "Two-factor authentication must be required."
  }

  assert {
    condition     = length(cloudflare_logpush_job.audit_logs) == 0
    error_message = "There is no destination, so there must be no job."
  }
}

run "sends_audit_logs_when_given_a_destination" {
  command = plan

  variables {
    audit_log_destination = "https://logs.example.com/cloudflare"
  }

  assert {
    condition     = cloudflare_logpush_job.audit_logs[0].dataset == "audit_logs_v2"
    error_message = "Audit logs must use the current dataset."
  }
}

run "sends_nothing_when_the_pipeline_has_no_destination" {
  command = plan

  variables {
    audit_log_destination = ""
  }

  assert {
    condition     = length(cloudflare_logpush_job.audit_logs) == 0
    error_message = "An empty destination must count as none."
  }
}

run "names_a_role_that_does_not_exist" {
  command = plan

  variables {
    members = { typo = { email = "typo@example.com", roles = ["Admin"] } }
  }

  expect_failures = [cloudflare_account_member.this]
}

run "refuses_too_many_super_administrators" {
  command = plan

  variables {
    max_super_administrators = 1
    members = {
      one = { email = "one@example.com", roles = ["Super Administrator - All Privileges"] }
      two = { email = "two@example.com", roles = ["Super Administrator - All Privileges"] }
    }
  }

  expect_failures = [var.members]
}

run "refuses_a_member_without_a_role" {
  command = plan

  variables {
    members = { nobody = { email = "nobody@example.com", roles = [] } }
  }

  expect_failures = [var.members]
}

run "refuses_to_run_without_alerts" {
  command = plan

  variables {
    alert_emails = []
  }

  expect_failures = [var.alert_emails]
}
