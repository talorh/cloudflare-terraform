# DNS transfers and DNS Firewall

Copies zones to and from other DNS providers, and protects name servers that you run yourself.

**Plan:** Enterprise. DNS Firewall is a paid add-on.

## Before you apply

- Agree on the TSIG secret with the other side, and set `TF_VAR_tsig_secret`.
- Allow Cloudflare's transfer addresses on your own servers.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- The TSIG secret is stored in state.
- Two providers need matching records. Check both answers with `dig` before you change the name servers.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_dns_firewall` | DNS Firewall Write | `<account_id>/<dns_firewall_id>` |
| `cloudflare_dns_zone_transfers_acl` | Account Settings Write | `<account_id>/<acl_id>` |
| `cloudflare_dns_zone_transfers_incoming` | DNS Write | `<zone_id>` |
| `cloudflare_dns_zone_transfers_outgoing` | DNS Write | `<zone_id>` |
| `cloudflare_dns_zone_transfers_peer` | Account Settings Write | `<account_id>/<peer_id>` |
| `cloudflare_dns_zone_transfers_tsig` | Account Settings Write | `<account_id>/<tsig_id>` |
<!-- table: end -->
