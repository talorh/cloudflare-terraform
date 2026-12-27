resource "cloudflare_r2_bucket" "documents" {
  account_id    = var.account_id
  name          = "documents"
  location      = "oc"
  storage_class = "Standard"

  lifecycle {
    prevent_destroy = true
  }
}

resource "cloudflare_r2_bucket" "events" {
  account_id = var.account_id
  name       = "events"
  location   = "oc"

  lifecycle {
    prevent_destroy = true
  }
}

# Keep the public r2.dev address off, and use your own domain so WAF and cache rules apply.
resource "cloudflare_r2_managed_domain" "documents" {
  account_id  = var.account_id
  bucket_name = cloudflare_r2_bucket.documents.name
  enabled     = false
}

resource "cloudflare_r2_custom_domain" "documents" {
  account_id  = var.account_id
  bucket_name = cloudflare_r2_bucket.documents.name
  zone_id     = var.zone_id
  domain      = "documents.${var.domain}"
  enabled     = true
  min_tls     = "1.2"
}

resource "cloudflare_r2_bucket_cors" "documents" {
  account_id  = var.account_id
  bucket_name = cloudflare_r2_bucket.documents.name

  rules = [{
    id              = "website"
    max_age_seconds = 3600
    allowed = {
      methods = ["GET"]
      origins = ["https://www.${var.domain}"]
    }
  }]
}

resource "cloudflare_r2_bucket_lifecycle" "documents" {
  account_id  = var.account_id
  bucket_name = cloudflare_r2_bucket.documents.name

  rules = [{
    id         = "clear-temporary-files"
    enabled    = true
    conditions = { prefix = "tmp/" }
    delete_objects_transition = {
      condition = { type = "Age", max_age = 2592000 }
    }
    # R2 gives a new bucket this rule. Setting any rule replaces it, so keep it here.
    abort_multipart_uploads_transition = {
      condition = { type = "Age", max_age = 604800 }
    }
  }]
}

# No R2 key can change or delete these files for seven years. Someone who can edit the bucket can still take the rule off.
resource "cloudflare_r2_bucket_lock" "documents" {
  account_id  = var.account_id
  bucket_name = cloudflare_r2_bucket.documents.name

  rules = [{
    id        = "statements-seven-years"
    enabled   = true
    prefix    = "statements/"
    condition = { type = "Age", max_age_seconds = 220752000 }
  }]
}

resource "cloudflare_queue" "uploads" {
  account_id = var.account_id
  queue_name = "document-uploads"
}

resource "cloudflare_r2_bucket_event_notification" "uploads" {
  account_id  = var.account_id
  bucket_name = cloudflare_r2_bucket.documents.name
  queue_id    = cloudflare_queue.uploads.id

  rules = [{
    description = "Tell the scanner about new uploads"
    actions     = ["PutObject", "CompleteMultipartUpload"]
    prefix      = "uploads/"
  }]
}

# Copies files from S3 the first time someone asks for them.
resource "cloudflare_r2_bucket_sippy" "documents" {
  account_id  = var.account_id
  bucket_name = cloudflare_r2_bucket.documents.name

  source = {
    cloud_provider    = "aws"
    bucket            = var.sippy_source.bucket
    region            = var.sippy_source.region
    access_key_id     = var.sippy_source.access_key_id
    secret_access_key = var.sippy_source_secret
  }

  destination = {
    cloud_provider    = "r2"
    access_key_id     = var.r2_access_key_id
    secret_access_key = var.r2_secret_access_key
  }
}
