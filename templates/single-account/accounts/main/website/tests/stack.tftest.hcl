# Plans against a mock provider, so no account or token is needed.
mock_provider "cloudflare" {}

variables {
  account_id = "0123456789abcdef0123456789abcdef"
  domain     = "example.com"
  records    = { website = { name = "example.com", type = "A", content = "192.0.2.10", proxied = true } }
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
