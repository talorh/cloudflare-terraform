output "network_operators_group_id" {
  description = "User group ID, for adding more members elsewhere."
  value       = cloudflare_user_group.network_operators.id
}
