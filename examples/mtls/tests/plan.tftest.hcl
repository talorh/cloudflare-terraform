# Plans against a mock provider, so no account or token is needed.
mock_provider "cloudflare" {}

variables {
  origin_pull_private_key = "test-only"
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
