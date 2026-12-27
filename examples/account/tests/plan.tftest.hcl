# Plans against a mock provider, so no account or token is needed.
mock_provider "cloudflare" {}

variables {
  alert_webhook_secret = "test-only"

  # Terraform can't mock a list of roles, so the role lookup only runs against a real account.
  members = {}
}

run "plans_cleanly" {
  command = plan
}

run "refuses_a_malformed_id" {
  command = plan

  variables {
    account_id = "not-an-id"
  }

  expect_failures = [var.account_id]
}
