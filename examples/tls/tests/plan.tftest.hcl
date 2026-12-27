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

run "requires_post_quantum_from_the_origin" {
  command = plan

  assert {
    condition     = contains(cloudflare_origin_tls_compliance_modes.this.value, "pqh") && cloudflare_zone_auto_origin_tls_kex.this.enabled
    error_message = "Cloudflare must ask the origin for post-quantum key exchange."
  }
}
