# zone-baseline

One domain with safe settings: the zone, DNSSEC, strict TLS, post-quantum key exchange, HTTPS for every visitor, HSTS, a
check for leaked passwords and its DNS records.

```hcl
module "zone" {
  source = "../../../modules/zone-baseline" # from accounts/<account>/<stack>

  account_id = var.account_id
  domain     = "example.com"

  records = {
    website = { name = "example.com", type = "A", content = "192.0.2.10", proxied = true }
  }
}
```

Add your own rules beside it, with `module.zone.zone_id`.

## What it sets

| Setting | Value | To change it |
|---|---|---|
| TLS between Cloudflare and your web server | Full (strict) | `settings = { ssl = "full" }` |
| Always use HTTPS | On | `settings` |
| Oldest TLS version allowed | 1.2 | `settings` |
| TLS 1.3 and automatic HTTPS rewrites | On | `settings` |
| Post-quantum key exchange with visitors | On, because TLS 1.3 is | |
| Post-quantum key exchange with your web server | Used when the server can | `post_quantum_origin = "require"`, once the server passes the test below |
| HSTS | On, and remembered for one day | `hsts_max_age` |
| DNSSEC | On | |
| Leaked password check | On | |
| Cloudflare's managed WAF rules | Off | `managed_rules = "log"`, then `"enforce"`. They need a Pro plan or higher, and `log` needs Enterprise |
| Zone hold | Off | `zone_hold = true`, on an Enterprise plan |

`variables.tf` describes every input, and `outputs.tf` every output.

## Before you use it

- **Strict TLS needs a valid certificate on your web server.** Without one, visitors see error 526. Check first, or start with
  `settings = { ssl = "full" }`.
- **Test your web server before you require post-quantum key exchange.** With `post_quantum_origin = "require"`, a server
  that can't do it gives visitors error 525. Run this from a machine with OpenSSL 3.5 or later, and look for
  `Negotiated TLS1.3 group: X25519MLKEM768`:

  ```bash
  openssl s_client -connect <server IP>:443 -servername <hostname> -groups X25519MLKEM768 </dev/null
  ```

  Going back to `"prefer"` weakens security, so the plan asks for a `no-post-quantum` line in `approvals.txt`.
- **Use it for a domain that's new to Cloudflare.** For one that's already there, let [discover](../../discover/README.md)
  write the code. Creating the zone again fails.
- After the first apply, set the name servers and the DS record at the company where you bought the domain. Both are in the
  outputs.
- Browsers remember HSTS. Raise `hsts_max_age` in steps, and only once HTTPS works everywhere.
- Taking a setting out of `settings` leaves it as it was in Cloudflare. Set the value you want instead.
