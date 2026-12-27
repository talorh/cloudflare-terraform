output "zone_id" {
  description = "ID of the zone, for the resources you add next to this module."
  value       = cloudflare_zone.this.id
}

output "name_servers" {
  description = "Name servers to set at your registrar."
  value       = cloudflare_zone.this.name_servers
}

output "ds_record" {
  description = "DS record to add at your registrar, so that DNSSEC works."
  value       = cloudflare_zone_dnssec.this.ds
}
