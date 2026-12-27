# Plans against a mock provider, so no account or token is needed.
mock_provider "cloudflare" {}

run "plans_cleanly" {
  command = plan
}

run "refuses_a_malformed_id" {
  command = plan

  variables {
    zone_id = "not-an-id"
  }

  expect_failures = [var.zone_id]
}

run "keeps_post_quantum_on" {
  command = plan

  assert {
    condition     = alltrue([for h in cloudflare_custom_hostname.customers : h.ssl.settings.tls_1_3 == "on"])
    error_message = "Every customer's hostname must allow TLS 1.3, which carries post-quantum key exchange."
  }
}
