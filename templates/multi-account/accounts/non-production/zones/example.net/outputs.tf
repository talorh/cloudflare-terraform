output "name_servers" {
  description = "Set these at your registrar."
  value       = module.zone.name_servers
}

output "ds_record" {
  description = "Add this at your registrar, so that DNSSEC works."
  value       = module.zone.ds_record
}
