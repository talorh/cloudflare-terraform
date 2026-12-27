# One of these exists in every account that uses Zero Trust. Import it before your first apply.
resource "cloudflare_zero_trust_gateway_settings" "this" {
  account_id = var.account_id

  settings = {
    activity_log       = { enabled = true }
    tls_decrypt        = { enabled = var.inspect_tls }
    protocol_detection = { enabled = true }
    certificate        = { id = cloudflare_zero_trust_gateway_certificate.this.id }

    antivirus = {
      enabled_download_phase = true
      enabled_upload_phase   = true
      fail_closed            = false
    }

    block_page = {
      enabled        = true
      name           = "Example"
      header_text    = "This site is blocked"
      footer_text    = "Ask the service desk if you need it for work."
      mailto_address = "servicedesk@example.com"
    }
  }
}

resource "cloudflare_zero_trust_gateway_certificate" "this" {
  account_id           = var.account_id
  activate             = true
  validity_period_days = 1826

  # Devices that trust the old certificate lose access if it disappears before the new one is ready.
  lifecycle {
    create_before_destroy = true
  }
}

resource "cloudflare_zero_trust_gateway_logging" "this" {
  account_id = var.account_id
  redact_pii = true

  settings_by_rule_type = {
    dns  = { log_all = true, log_blocks = true }
    http = { log_all = false, log_blocks = true }
    l4   = { log_all = false, log_blocks = true }
  }
}

resource "cloudflare_zero_trust_connectivity_settings" "this" {
  account_id           = var.account_id
  icmp_proxy_enabled   = true
  offramp_warp_enabled = true
}
