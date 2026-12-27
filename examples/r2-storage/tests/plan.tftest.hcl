# Plans against a mock provider, so no account or token is needed.
mock_provider "cloudflare" {}

variables {
  sippy_source_secret  = "test-only"
  r2_secret_access_key = "test-only"
  catalog_token        = "test-only"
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
