# Workers for Platforms: run code your customers write, kept apart from your own.
resource "cloudflare_workers_for_platforms_dispatch_namespace" "customers" {
  account_id = var.account_id
  name       = "customers"
}

# Workers VPC: lets a Worker call a private service through a tunnel.
resource "cloudflare_connectivity_directory_service" "private_api" {
  account_id = var.account_id
  name       = "private-api"
  type       = "http"
  https_port = 443

  host = {
    hostname = "api.internal.example"
    resolver_network = {
      tunnel_id = var.private_api_tunnel_id
    }
  }
}
