# One front door for the MCP servers that AI agents use.
resource "cloudflare_zero_trust_access_ai_controls_mcp_server" "docs" {
  account_id  = var.account_id
  id          = "docs"
  name        = "Internal docs"
  description = "Search the internal handbook"
  hostname    = "https://docs-mcp.${var.domain}/mcp"
  auth_type   = "unauthenticated"
}

resource "cloudflare_zero_trust_access_ai_controls_mcp_portal" "staff" {
  account_id  = var.account_id
  id          = "staff"
  name        = "Staff tools"
  description = "Approved MCP servers for staff"
  hostname    = "mcp.${var.domain}"

  servers = [{
    server_id        = cloudflare_zero_trust_access_ai_controls_mcp_server.docs.id
    default_disabled = false
    on_behalf        = true
  }]
}

resource "cloudflare_zero_trust_access_application" "mcp_portal" {
  account_id = var.account_id
  name       = "MCP portal"
  type       = "mcp_portal"
  domain     = cloudflare_zero_trust_access_ai_controls_mcp_portal.staff.hostname
  policies   = [{ id = cloudflare_zero_trust_access_policy.staff.id, precedence = 1 }]
}
