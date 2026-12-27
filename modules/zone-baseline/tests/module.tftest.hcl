mock_provider "cloudflare" {}

variables {
  account_id = "0123456789abcdef0123456789abcdef"
  domain     = "example.com"
}

run "is_secure_by_default" {
  command = plan

  assert {
    condition     = cloudflare_zone_setting.this["ssl"].value == "strict"
    error_message = "Cloudflare must check the origin's certificate."
  }

  assert {
    condition     = cloudflare_zone_setting.this["min_tls_version"].value == "1.2"
    error_message = "TLS 1.0 and 1.1 must stay off."
  }

  assert {
    condition     = cloudflare_zone_dnssec.this.status == "active"
    error_message = "DNSSEC must be on."
  }

  assert {
    condition     = cloudflare_zone_setting.this["tls_1_3"].value == "on"
    error_message = "TLS 1.3 must be on, because visitors only get post-quantum key exchange with it."
  }

  assert {
    condition     = cloudflare_zone_auto_origin_tls_kex.this.enabled
    error_message = "Cloudflare must look for post-quantum key exchange on the web server."
  }

  assert {
    condition     = length(cloudflare_origin_tls_compliance_modes.this.value) == 0
    error_message = "Until someone asks for it, a web server without post-quantum key exchange must keep working."
  }

  assert {
    condition     = length(cloudflare_ruleset.managed) == 0 && length(cloudflare_zone_hold.this) == 0
    error_message = "Paid features must stay off until someone asks for them."
  }
}

run "lets_you_change_a_setting" {
  command = plan

  variables {
    settings = { min_tls_version = "1.3", brotli = "on" }
  }

  assert {
    condition     = cloudflare_zone_setting.this["min_tls_version"].value == "1.3" && cloudflare_zone_setting.this["ssl"].value == "strict"
    error_message = "Your settings must win, and the rest of the baseline must stay."
  }
}

run "logs_managed_rules_first" {
  command = plan

  variables {
    managed_rules = "log"
  }

  assert {
    condition     = alltrue([for r in cloudflare_ruleset.managed[0].rules : r.action_parameters.overrides.action == "log"])
    error_message = "Every managed ruleset must only log."
  }
}

run "enforces_managed_rules" {
  command = plan

  variables {
    managed_rules = "enforce"
  }

  assert {
    condition     = alltrue([for r in cloudflare_ruleset.managed[0].rules : r.action_parameters.overrides == null])
    error_message = "Enforcing must keep the action Cloudflare recommends."
  }
}

run "requires_post_quantum_to_the_web_server" {
  command = plan

  variables {
    post_quantum_origin = "require"
  }

  assert {
    condition     = cloudflare_origin_tls_compliance_modes.this.value == tolist(["pqh"])
    error_message = "Cloudflare must offer the web server post-quantum key exchange only."
  }

  assert {
    condition     = cloudflare_zone_auto_origin_tls_kex.this.enabled
    error_message = "Cloudflare must keep choosing the key share it sends first."
  }
}

run "accepts_a_domain_in_another_script" {
  command = plan

  variables {
    domain = "xn--e1afmkfd.xn--p1ai"
  }

  assert {
    condition     = cloudflare_zone.this.name == "xn--e1afmkfd.xn--p1ai"
    error_message = "An internationalised domain name must be accepted."
  }
}

run "refuses_a_url_as_the_domain" {
  command = plan

  variables {
    domain = "https://example.com"
  }

  expect_failures = [var.domain]
}

run "refuses_to_proxy_a_text_record" {
  command = plan

  variables {
    records = { bad = { name = "example.com", type = "TXT", content = "\"v=spf1 -all\"", proxied = true } }
  }

  expect_failures = [var.records]
}

run "refuses_an_unknown_managed_rules_mode" {
  command = plan

  variables {
    managed_rules = "maybe"
  }

  expect_failures = [var.managed_rules]
}

run "refuses_a_negative_hsts_age" {
  command = plan

  variables {
    hsts_max_age = -1
  }

  expect_failures = [var.hsts_max_age]
}

run "refuses_an_unknown_post_quantum_mode" {
  command = plan

  variables {
    post_quantum_origin = "maybe"
  }

  expect_failures = [var.post_quantum_origin]
}
