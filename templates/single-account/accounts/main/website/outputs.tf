output "name_servers" {
  description = "Set these at the company where you bought the domain."
  value       = module.zone.name_servers
}

output "ds_record" {
  description = "Add this at the same company, so that DNSSEC works."
  value       = module.zone.ds_record
}
