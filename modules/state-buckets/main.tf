locals {
  day = 86400

  # A bucket with a jurisdiction has its own address.
  host = join(".", compact([
    var.account_id,
    var.jurisdiction == "default" ? "" : var.jurisdiction,
    "r2.cloudflarestorage.com",
  ]))
}

resource "cloudflare_r2_bucket" "state" {
  account_id   = var.account_id
  name         = var.bucket_name
  jurisdiction = var.jurisdiction

  lifecycle {
    prevent_destroy = true
  }
}

resource "cloudflare_r2_bucket" "backup" {
  account_id   = var.account_id
  name         = "${var.bucket_name}-backup"
  jurisdiction = var.jurisdiction

  lifecycle {
    prevent_destroy = true
  }
}

# No R2 key can overwrite or delete a backup until it reaches this age. Someone who can edit the bucket can still take the
# rule off, so few people should have that permission.
resource "cloudflare_r2_bucket_lock" "backup" {
  account_id   = var.account_id
  bucket_name  = cloudflare_r2_bucket.backup.name
  jurisdiction = var.jurisdiction

  rules = [{
    id      = "keep-backups"
    enabled = true
    prefix  = ""
    condition = {
      type            = "Age"
      max_age_seconds = var.backup_lock_days * local.day
    }
  }]
}

resource "cloudflare_r2_bucket_lifecycle" "backup" {
  account_id   = var.account_id
  bucket_name  = cloudflare_r2_bucket.backup.name
  jurisdiction = var.jurisdiction

  rules = [{
    id         = "delete-old-backups"
    enabled    = true
    conditions = { prefix = "" }
    # R2 gives a new bucket this rule. Setting any rule replaces it, so keep it here.
    abort_multipart_uploads_transition = {
      condition = {
        type    = "Age"
        max_age = 7 * local.day
      }
    }
    delete_objects_transition = {
      condition = {
        type    = "Age"
        max_age = var.backup_keep_days * local.day
      }
    }
  }]
}
