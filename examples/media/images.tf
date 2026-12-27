resource "cloudflare_image_variant" "thumbnail" {
  account_id                = var.account_id
  id                        = "thumbnail"
  never_require_signed_urls = true

  options = {
    fit      = "cover"
    width    = 320
    height   = 180
    metadata = "none"
  }
}

resource "cloudflare_image" "logo" {
  account_id          = var.account_id
  id                  = "logo"
  url                 = "https://assets.${var.domain}/logo.png"
  require_signed_urls = false
}
