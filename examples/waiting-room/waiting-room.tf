resource "cloudflare_waiting_room" "tickets" {
  zone_id              = var.zone_id
  name                 = "ticket_sales"
  description          = "Protects ticket sales on busy days."
  host                 = "tickets.${var.domain}"
  path                 = "/"
  total_active_users   = 2000
  new_users_per_minute = 500
  session_duration     = 10
  queueing_method      = "fifo"
  suspended            = false

  cookie_attributes = {
    samesite = "auto"
    secure   = "auto"
  }
}

resource "cloudflare_waiting_room_event" "grand_final" {
  zone_id                = var.zone_id
  waiting_room_id        = cloudflare_waiting_room.tickets.id
  name                   = "grand_final"
  description            = "Extra capacity for the grand final."
  prequeue_start_time    = "2027-09-25T21:30:00Z"
  event_start_time       = "2027-09-25T22:00:00Z"
  event_end_time         = "2027-09-26T02:00:00Z"
  total_active_users     = 5000
  new_users_per_minute   = 1000
  shuffle_at_event_start = true
}

resource "cloudflare_waiting_room_rules" "tickets" {
  zone_id         = var.zone_id
  waiting_room_id = cloudflare_waiting_room.tickets.id

  rules = [{
    description = "Staff skip the queue"
    expression  = "ip.src in {192.0.2.0/24}"
    action      = "bypass_waiting_room"
    enabled     = true
  }]
}

# Lets search engines past every waiting room in the zone.
resource "cloudflare_waiting_room_settings" "this" {
  zone_id                      = var.zone_id
  search_engine_crawler_bypass = true
}
