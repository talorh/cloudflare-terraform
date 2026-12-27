# Plans against a mock provider, so no account or token is needed.
mock_provider "cloudflare" {}

# The stack imports the account, which a mock provider can't do. This stands in for the real one.
override_resource {
  target = module.account.cloudflare_account.this
}

variables {
  account_id   = "0123456789abcdef0123456789abcdef"
  account_name = "Our non-production"
  alert_emails = ["cloudflare-alerts@example.com"]

  # The mock provider has no roles to look up, so test without your members.
  members = {}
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

run "refuses_the_placeholder_name" {
  command = plan

  variables {
    account_name = "Example account"
  }

  expect_failures = [var.account_name]
}

run "refuses_an_empty_name" {
  command = plan

  variables {
    account_name = " "
  }

  expect_failures = [var.account_name]
}
