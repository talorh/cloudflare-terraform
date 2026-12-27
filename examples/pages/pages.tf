# For a new site, look at Workers static assets first. Use this for sites already on Pages.
resource "cloudflare_pages_project" "website" {
  account_id        = var.account_id
  name              = "website"
  production_branch = "main"

  build_config = {
    build_command   = "npm run build"
    destination_dir = "dist"
  }

  source = {
    type = "github"
    config = {
      owner                          = var.repository.owner
      repo_name                      = var.repository.name
      production_branch              = "main"
      production_deployments_enabled = true
      preview_deployment_setting     = "all"
      pr_comments_enabled            = true
    }
  }

  deployment_configs = {
    production = {
      compatibility_date = "2026-12-01"
      env_vars = {
        ENVIRONMENT = { type = "plain_text", value = "production" }
      }
    }
    preview = {
      compatibility_date = "2026-12-01"
      env_vars = {
        ENVIRONMENT = { type = "plain_text", value = "preview" }
      }
    }
  }
}

resource "cloudflare_pages_domain" "www" {
  account_id   = var.account_id
  project_name = cloudflare_pages_project.website.name
  name         = "www.${var.domain}"
}

resource "cloudflare_dns_record" "www" {
  zone_id = var.zone_id
  name    = "www.${var.domain}"
  type    = "CNAME"
  content = cloudflare_pages_project.website.subdomain
  proxied = true
  ttl     = 1
}
