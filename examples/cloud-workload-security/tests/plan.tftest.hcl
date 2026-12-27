# Plans against a mock provider, so no account or token is needed.
mock_provider "cloudflare" {}

variables {
  proxy_password = "test-only-password"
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
