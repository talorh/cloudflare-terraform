module "buckets" {
  source = "../../../../../modules/state-buckets"

  account_id   = var.account_id
  bucket_name  = var.bucket_name
  jurisdiction = var.jurisdiction
}
