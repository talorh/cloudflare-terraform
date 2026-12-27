# IDs of the profiles Cloudflare maintains. They are the same in every account.
locals {
  credentials_profile  = "c8932cc4-3312-4152-8041-f3f257122dc4"
  ai_credentials_entry = "906fcb91-2eb5-4534-8f86-f95214b651eb"
}

resource "cloudflare_zero_trust_dlp_settings" "this" {
  account_id          = var.account_id
  ocr                 = true
  ai_context_analysis = true

  payload_logging = {
    masking_level = "full"
    public_key    = var.payload_public_key
  }
}

resource "cloudflare_zero_trust_dlp_predefined_profile" "credentials" {
  account_id           = var.account_id
  profile_id           = local.credentials_profile
  allowed_match_count  = 0
  confidence_threshold = "high"
  ocr_enabled          = true

  # Cloudflare refuses OCR in a profile until it's on for the account.
  depends_on = [cloudflare_zero_trust_dlp_settings.this]
}

resource "cloudflare_zero_trust_dlp_predefined_entry" "ai_credentials" {
  account_id = var.account_id
  entry_id   = local.ai_credentials_entry
  enabled    = true
}

resource "cloudflare_zero_trust_dlp_proximity_validator" "account_words" {
  account_id = var.account_id
  name       = "Words near an account number"

  words = [
    { word = "account", weight = "strong" },
    { word = "customer", weight = "strong" },
    { word = "number", weight = "weak" },
  ]
}

resource "cloudflare_zero_trust_dlp_custom_entry" "account_number" {
  account_id    = var.account_id
  name          = "Customer account number"
  description   = "Account numbers, in the form our systems write them"
  enabled       = true
  pattern       = { regex = "[A-Z]{2}[0-9]{8}" }
  validator_ids = [cloudflare_zero_trust_dlp_proximity_validator.account_words.id]
}

resource "cloudflare_zero_trust_dlp_custom_profile" "customer_data" {
  account_id           = var.account_id
  name                 = "Customer data"
  description          = "Anything that identifies a customer's account"
  allowed_match_count  = 0
  confidence_threshold = "medium"
  ocr_enabled          = true

  shared_entries = [{
    entry_id   = cloudflare_zero_trust_dlp_custom_entry.account_number.id
    entry_type = "custom"
    enabled    = true
  }]

  # Cloudflare refuses OCR in a profile until it's on for the account.
  depends_on = [cloudflare_zero_trust_dlp_settings.this]
}

# A profile does nothing until a Gateway rule uses it.
resource "cloudflare_zero_trust_gateway_policy" "customer_data" {
  account_id  = var.account_id
  name        = "Block customer data uploads"
  description = "Stops customer data leaving the company"
  precedence  = 20000
  enabled     = true
  action      = "block"
  filters     = ["http"]
  traffic     = "any(dlp.profiles[*] in {\"${cloudflare_zero_trust_dlp_custom_profile.customer_data.id}\"})"

  rule_settings = {
    payload_log = { enabled = true }
  }
}
