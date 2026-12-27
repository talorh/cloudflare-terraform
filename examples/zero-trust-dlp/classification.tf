# Labels for your own data classification scheme.
resource "cloudflare_zero_trust_dlp_sensitivity_group" "classification" {
  account_id  = var.account_id
  name        = "Classification"
  description = "Company data classification"
}

resource "cloudflare_zero_trust_dlp_sensitivity_level" "levels" {
  for_each = toset(["Internal", "Confidential"])

  account_id           = var.account_id
  sensitivity_group_id = cloudflare_zero_trust_dlp_sensitivity_group.classification.id
  name                 = each.key
}

resource "cloudflare_zero_trust_dlp_sensitivity_level_order" "classification" {
  account_id           = var.account_id
  sensitivity_group_id = cloudflare_zero_trust_dlp_sensitivity_group.classification.id
  level_ids            = [for name in ["Internal", "Confidential"] : cloudflare_zero_trust_dlp_sensitivity_level.levels[name].id]
}

resource "cloudflare_zero_trust_dlp_data_tag_category" "regulation" {
  account_id = var.account_id
  name       = "Regulation"
}

resource "cloudflare_zero_trust_dlp_data_tag" "privacy" {
  account_id  = var.account_id
  category_id = cloudflare_zero_trust_dlp_data_tag_category.regulation.id
  name        = "Privacy Act"
}

resource "cloudflare_zero_trust_dlp_data_class" "customer_accounts" {
  account_id  = var.account_id
  name        = "Customer accounts"
  description = "Customer account numbers"
  expression  = "dlp_match(dlp.entries[\"${cloudflare_zero_trust_dlp_custom_entry.account_number.id}\"])"
  data_tags   = [cloudflare_zero_trust_dlp_data_tag.privacy.id]

  sensitivity_levels = [{
    group_id = cloudflare_zero_trust_dlp_sensitivity_group.classification.id
    level_id = cloudflare_zero_trust_dlp_sensitivity_level.levels["Confidential"].id
  }]
}
