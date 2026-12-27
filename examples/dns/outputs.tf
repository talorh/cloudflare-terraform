output "ds_record" {
  description = "DS record to add at your registrar."
  value       = cloudflare_zone_dnssec.this.ds
}
