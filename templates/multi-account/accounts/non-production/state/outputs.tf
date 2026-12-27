output "backend_hcl" {
  description = "The backend.hcl for this account. tools/first_run.py writes it for you."
  value       = module.buckets.backend_hcl
}
