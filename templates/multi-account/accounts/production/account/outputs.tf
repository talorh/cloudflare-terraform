output "sends_audit_logs" {
  description = "Whether audit logs go to a log store outside Cloudflare."
  value       = module.account.sends_audit_logs
}
