# Waiting room

Holds visitors in a queue when a page is busy.

**Plan:** Business and Enterprise include a basic one. [More features need the advanced add-on](https://developers.cloudflare.com/waiting-room/plans/).

## Before you apply

- Work out how many people your site can serve at once. That number is `total_active_users`.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- Test it on a quiet path first. A limit that is too low sends real customers to the queue.
- The event and the rules need the advanced add-on. Take them out if you don't have it, or Cloudflare refuses them.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_waiting_room` | Waiting Rooms Write | `<zone_id>/<waiting_room_id>` |
| `cloudflare_waiting_room_event` | Waiting Rooms Write | `<zone_id>/<waiting_room_id>/<event_id>` |
| `cloudflare_waiting_room_rules` | Waiting Rooms Write | `<zone_id>/<waiting_room_id>` |
| `cloudflare_waiting_room_settings` | Waiting Rooms Write | `<zone_id>` |
<!-- table: end -->
