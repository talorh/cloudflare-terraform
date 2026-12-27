# Cloudflare WAN, Magic Transit and Network Firewall

Connects your sites to Cloudflare with tunnels, filters packets, and warns you about network attacks.

**Plan:** Enterprise. Network Flow also has a free version.

## Before you apply

- Get your tunnel addresses from your account team or the dashboard.
- Set the other end of each tunnel on your router, and set `TF_VAR_ipsec_psk`.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- A route with a lower priority number wins. Add new routes with a higher number, test, then lower it.
- A firewall rule applies to every packet. Start with it turned off or logging, and keep a way into your network that doesn't depend on it.
- Cloudflare WAN used to be called Magic WAN, so the resources still have the old name.
- An IPsec tunnel is post-quantum only if your router's IKEv2 proposal adds ML-KEM to DH group 20. Set that on the router:
  nothing here controls it. A GRE tunnel isn't encrypted at all.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_magic_network_monitoring_configuration` | Magic Network Monitoring Config Write | Can't be imported |
| `cloudflare_magic_network_monitoring_rule` | Magic Network Monitoring Config Write | `<account_id>/<rule_id>` |
| `cloudflare_magic_transit_cf1_site` | Magic WAN Write | `<account_id>/<cf1_site_id>` |
| `cloudflare_magic_transit_connector` | Magic WAN Write | `<account_id>/<connector_id>` |
| `cloudflare_magic_transit_site` | Magic WAN Write | `<account_id>/<site_id>` |
| `cloudflare_magic_transit_site_acl` | Magic WAN Write | `<account_id>/<site_id>/<acl_id>` |
| `cloudflare_magic_transit_site_lan` | Magic WAN Write | `<account_id>/<site_id>/<lan_id>` |
| `cloudflare_magic_transit_site_wan` | Magic WAN Write | `<account_id>/<site_id>/<wan_id>` |
| `cloudflare_magic_wan_bgp_filter_profile` | Magic WAN Write | `<account_id>/<profile_id>` |
| `cloudflare_magic_wan_gre_tunnel` | Magic WAN Write | `<account_id>/<gre_tunnel_id>` |
| `cloudflare_magic_wan_ipsec_tunnel` | Magic WAN Write | `<account_id>/<ipsec_tunnel_id>` |
| `cloudflare_magic_wan_static_route` | Magic WAN Write | `<account_id>/<route_id>` |
| `cloudflare_ruleset`, `ddos_l4` | L4 DDoS Managed Ruleset Write | `accounts/<account_id>/<ruleset_id>` |
| `cloudflare_ruleset`, `magic_transit` | Magic Firewall Write | `accounts/<account_id>/<ruleset_id>` |
<!-- table: end -->
