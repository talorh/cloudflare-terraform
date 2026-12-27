# Plans against a mock provider, so no account or token is needed.
mock_provider "cloudflare" {}

variables {
  crowdstrike_client_secret = "test-only"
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

run "keeps_post_quantum_on" {
  command = plan

  assert {
    condition = (
      cloudflare_zero_trust_device_default_profile.this.tunnel_protocol == "masque" &&
      cloudflare_zero_trust_device_custom_profile.contractors.tunnel_protocol == "masque"
    )
    error_message = "Every device profile must use MASQUE, because WireGuard has no post-quantum key exchange."
  }
}
