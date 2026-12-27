# Holds the settings of a video you have already uploaded. Terraform can't upload one.
resource "cloudflare_stream" "welcome" {
  identifier          = var.video_id
  account_id          = var.account_id
  creator             = "marketing"
  allowed_origins     = [var.domain]
  require_signed_urls = true
  meta                = jsonencode({ name = "Welcome video" })
}

resource "cloudflare_stream_caption_language" "english" {
  account_id = var.account_id
  identifier = var.video_id
  language   = "en"
  file       = "${path.module}/captions/en.vtt"
}

resource "cloudflare_stream_audio_track" "commentary" {
  account_id = var.account_id
  identifier = var.video_id
  label      = "Commentary"
  default    = false
}

resource "cloudflare_stream_download" "welcome" {
  account_id = var.account_id
  identifier = var.video_id
}

resource "cloudflare_stream_watermark" "brand" {
  account_id = var.account_id
  name       = "brand"
  url        = "https://assets.${var.domain}/watermark.png"
  position   = "lowerRight"
  opacity    = 0.6
  padding    = 0.05
  scale      = 0.1
}

# Signs video links. The private key is stored in state.
resource "cloudflare_stream_key" "signing" {
  account_id = var.account_id
}

resource "cloudflare_stream_webhook" "ready" {
  account_id       = var.account_id
  notification_url = "https://api.${var.domain}/hooks/stream"
}
