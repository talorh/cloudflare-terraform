output "staff_policy_id" {
  description = "ID of the policy to use in each application."
  value       = cloudflare_zero_trust_access_policy.staff.id
}
