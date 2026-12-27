output "sends_audit_logs" {
  description = "Whether audit logs go to a log store outside Cloudflare."
  value       = length(cloudflare_logpush_job.audit_logs) == 1
}
