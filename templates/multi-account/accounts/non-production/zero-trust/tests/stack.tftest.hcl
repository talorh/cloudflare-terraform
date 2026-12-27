# Plans against a mock provider, so no account or token is needed.
mock_provider "cloudflare" {}

variables {
  account_id   = "0123456789abcdef0123456789abcdef"
  staff_domain = "example.com"
}

run "plans_cleanly" {
  command = plan
}

run "refuses_the_placeholder_account" {
  command = plan

  variables {
    account_id = "00000000000000000000000000000000"
  }

  expect_failures = [var.account_id]
}

run "refuses_a_week_long_session" {
  command = plan

  variables {
    session_duration = "168h"
  }

  expect_failures = [var.session_duration]
}
