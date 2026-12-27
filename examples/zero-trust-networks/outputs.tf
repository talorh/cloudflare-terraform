output "tunnel_id" {
  description = "Get the token cloudflared needs with: cf tunnels token get <tunnel_id>"
  value       = cloudflare_zero_trust_tunnel_cloudflared.sydney.id
}
