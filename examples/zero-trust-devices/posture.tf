resource "cloudflare_zero_trust_device_posture_rule" "disk_encryption" {
  for_each = toset(["windows", "mac"])

  account_id  = var.account_id
  name        = "Disk encryption on ${each.key}"
  description = "Every disk has to be encrypted"
  type        = "disk_encryption"
  schedule    = "5m"
  match       = [{ platform = each.key }]
  input       = { require_all = true }
}

resource "cloudflare_zero_trust_device_posture_rule" "macos_version" {
  account_id  = var.account_id
  name        = "Supported macOS version"
  description = "macOS still gets security updates"
  type        = "os_version"
  schedule    = "5m"
  match       = [{ platform = "mac" }]

  input = {
    operating_system = "mac"
    operator         = ">="
    version          = "15.0.0"
  }
}

resource "cloudflare_zero_trust_device_posture_integration" "crowdstrike" {
  account_id = var.account_id
  name       = "CrowdStrike"
  type       = "crowdstrike_s2s"
  interval   = "10m"

  config = {
    api_url       = var.crowdstrike.api_url
    client_id     = var.crowdstrike.client_id
    client_secret = var.crowdstrike_client_secret
    customer_id   = var.crowdstrike.customer_id
  }
}
