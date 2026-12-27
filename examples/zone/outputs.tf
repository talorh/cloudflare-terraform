output "zone_id" {
  description = "Zone ID that the other examples ask for."
  value       = cloudflare_zone.this.id
}

output "name_servers" {
  description = "Set these at your registrar to make the zone active."
  value       = cloudflare_zone.this.name_servers
}
