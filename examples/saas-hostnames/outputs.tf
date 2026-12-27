output "ownership_records" {
  description = "Record each customer adds to prove they own the hostname."
  value       = { for name, host in cloudflare_custom_hostname.customers : name => host.ownership_verification }
}
