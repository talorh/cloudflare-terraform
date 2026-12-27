# Tunnels and private networks

Connects private servers and whole networks to Cloudflare, without opening a port.

**Plan:** All plans.

## Before you apply

- Pick two servers to run `cloudflared` on, so one can restart without an outage.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- Get the token that `cloudflared` needs with `cf tunnels token get <tunnel ID>`. Anyone who has it can run your tunnel, so keep it in your vault.
- A private range must not overlap another site's. If it does, use a virtual network.
- To install `cloudflared` on many servers, use Ansible or Helm. Terraform makes the tunnel and doesn't touch the server.
- `cloudflared` uses post-quantum key exchange when it can, and falls back when it can't. Run it with `--post-quantum` to refuse
  the fallback. Use version 2026.5.0 or later, which does this over both QUIC and HTTP/2.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_dns_record` | DNS Write | `<zone_id>/<dns_record_id>` |
| `cloudflare_zero_trust_network_hostname_route` | Cloudflare Tunnel Write | `<account_id>/<hostname_route_id>` |
| `cloudflare_zero_trust_tunnel_cloudflared` | Cloudflare Tunnel Write | `<account_id>/<tunnel_id>` |
| `cloudflare_zero_trust_tunnel_cloudflared_config` | Cloudflare Tunnel Write | `<account_id>/<tunnel_id>` |
| `cloudflare_zero_trust_tunnel_cloudflared_route` | Cloudflare Tunnel Write | `<account_id>/<route_id>` |
| `cloudflare_zero_trust_tunnel_cloudflared_virtual_network` | Cloudflare Tunnel Write | `<account_id>/<virtual_network_id>` |
| `cloudflare_zero_trust_tunnel_warp_connector` | Cloudflare One Connector: WARP Write | `<account_id>/<tunnel_id>` |
| `cloudflare_zero_trust_tunnel_warp_connector_config` | Cloudflare One Connector: WARP Write | `<account_id>/<tunnel_id>` |
<!-- table: end -->
