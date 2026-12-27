# Tells Cloudflare's threat team what you care about, so their reports match.
resource "cloudflare_cloudforce_one_request_priority" "payments" {
  account_id  = var.account_id
  labels      = ["DoS", "CVE"]
  priority    = 1
  requirement = "Attacks on Australian payment systems"
  tlp         = "amber"
}

# Each request uses part of your quota. Terraform suits standing requests, not urgent ones.
resource "cloudflare_cloudforce_one_request" "quarterly_review" {
  account_id   = var.account_id
  request_type = "Victomology"
  summary      = "Quarterly review of attacks on our industry"
  content      = "Which groups attacked companies in our industry this quarter, and how?"
  priority     = "routine"
  tlp          = "amber"
}

resource "cloudflare_cloudforce_one_request_message" "context" {
  account_id = var.account_id
  request_id = cloudflare_cloudforce_one_request.quarterly_review.id
  content    = "Please cover card payments as well as transfers."
}

# Attaches a file to the request.
resource "cloudflare_cloudforce_one_request_asset" "indicators" {
  account_id = var.account_id
  request_id = cloudflare_cloudforce_one_request.quarterly_review.id
  page       = 1
  per_page   = 10
  source     = "${path.module}/files/indicators.txt"
}
