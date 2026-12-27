# Plans against a mock provider, so no account or token is needed.
mock_provider "cloudflare" {}

variables {
  account_id = "0123456789abcdef0123456789abcdef"
  domain     = "example.net"
  records    = { website = { name = "www.example.net", type = "A", content = "192.0.2.10", proxied = true } }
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

run "blocks_the_countries_you_list" {
  command = plan

  variables {
    blocked_countries = ["KP", "IR"]
  }

  assert {
    condition     = cloudflare_ruleset.custom.rules[0].expression == "ip.src.country in {\"IR\" \"KP\"}"
    error_message = "The rule must list each country in quotes."
  }
}

run "refuses_a_country_name" {
  command = plan

  variables {
    blocked_countries = ["Iran"]
  }

  expect_failures = [var.blocked_countries]
}
