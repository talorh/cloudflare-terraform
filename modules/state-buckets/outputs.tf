output "backend_hcl" {
  description = "The backend.hcl that points every stack in this account at the state bucket. It holds no secrets."
  value       = <<-EOT
    # Where Terraform keeps state for this account. The keys come from AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY.
    bucket                      = "${cloudflare_r2_bucket.state.name}"
    region                      = "auto"
    endpoints                   = { s3 = "https://${local.host}" }
    use_lockfile                = true
    use_path_style              = true
    skip_credentials_validation = true
    skip_metadata_api_check     = true
    skip_region_validation      = true
    skip_requesting_account_id  = true
    skip_s3_checksum            = true
  EOT
}

output "buckets" {
  description = "Names of the state bucket and its backup."
  value       = [cloudflare_r2_bucket.state.name, cloudflare_r2_bucket.backup.name]
}
