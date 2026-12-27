# Plans against a mock provider, so no account or token is needed.
mock_provider "cloudflare" {}

variables {
  logpush_destination     = "s3://example-logs/http/{DATE}?region=ap-southeast-2"
  logpush_ownership_token = "test-only"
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
