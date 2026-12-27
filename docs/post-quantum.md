# Post-quantum encryption

Everything this project sets up uses post-quantum key exchange wherever Cloudflare offers it and the other end can do it.
One switch is left to you, because it can take a website down: requiring it from your web server.

Key exchange is the part that matters today. Someone can record your traffic now and decrypt it once a large quantum computer
exists. Post-quantum key exchange stops that. Cloudflare uses `X25519MLKEM768`, which pairs the usual algorithm with ML-KEM.

Checked on 27 December 2026, against Terraform 1.17.3, provider 5.30.0 and
[Cloudflare's list of products](https://developers.cloudflare.com/ssl/post-quantum-cryptography/pqc-cloudflare-products/).

## Your traffic

| Connection | Post-quantum? | What sets it here | Left for you |
|---|---|---|---|
| Visitor to Cloudflare | Yes, for every browser and client that can | `tls_1_3 = "on"` in `modules/zone-baseline` | Nothing. Older clients still connect, without it |
| A customer's hostname to Cloudflare | Yes, the same way | `tls_1_3 = "on"` in `examples/saas-hostnames` | Nothing |
| Cloudflare to your web server | Where the server can | Automatic key exchange, on in `modules/zone-baseline` | [Require it](#require-it-from-your-web-server), once the server passes the test |
| `cloudflared` to Cloudflare | Yes, and it falls back if it has to | Nothing to set in Terraform | Run it with `--post-quantum` to refuse the fallback. Use version 2026.5.0 or later |
| Laptops and phones to Cloudflare | Yes, over MASQUE | `tunnel_protocol = "masque"` in every profile of `examples/zero-trust-devices` | Keep the client up to date. WireGuard has none |
| Gateway to the websites your staff visit | Where the website can | Nothing to set | Nothing |
| SSH through Access for Infrastructure | Where your SSH client and server can | Nothing to set | Nothing |
| IPsec tunnel from your router | Only if the router asks for it | Nothing: Cloudflare has no setting for it | Add ML-KEM to DH group 20 in the router's IKEv2 proposal |
| GRE tunnel | No. GRE doesn't encrypt | | Use IPsec |

An Enterprise zone starts with classical key exchange to its web server. Cloudflare tests the server first, and that can take
several weeks. Requiring it doesn't wait for that test.

## This project's own connections

| Connection | Post-quantum? | How we know |
|---|---|---|
| Terraform to the Cloudflare API | Yes | The provider connected to a test server that accepts nothing else |
| Terraform to state in R2 | Yes | The same test, and R2's endpoint negotiated it |
| Terraform to HCP Terraform | **No** | `app.terraform.io` chose classical `X25519` when offered both |
| `discover.py` and `state_backup.py` | With OpenSSL 3.5 or later in your Python | `python3 -c "import ssl; print(ssl.OPENSSL_VERSION)"` |
| Git and the pipeline's own service | `gitlab.com` yes. `github.com` and `dev.azure.com` no | A handshake that offered both |

Three things follow.

- **State holds secrets, so choose its home with this in mind.** State in R2 travels with post-quantum key exchange. State in
  HCP Terraform doesn't yet. That's HashiCorp's to change.
- **An old Python is not a leak of your state.** `state_backup.py` asks R2 to make each copy, so state never passes through it.
  `discover.py` does read your settings over that connection, so run it where OpenSSL is 3.5 or later. It tells you when
  it isn't.
- **Tokens pass through your pipeline's service.** Give every token an end date and rotate it. A recorded token is worth nothing
  once it has expired.

To see what your own machine negotiates, run this and look for `kex=X25519MLKEM768`:

```bash
python3 -c "import urllib.request as u; print(u.urlopen('https://api.cloudflare.com/cdn-cgi/trace').read().decode())"
```

## Require it from your web server

By default Cloudflare uses post-quantum key exchange with your web server when the server can, and classical when it can't.
Nothing breaks. To refuse the classical kind:

1. Test every server that Cloudflare connects to, including the ones behind a load balancer and any API your Workers call. It
   needs OpenSSL 3.5 or later on the machine you test from.

   ```bash
   openssl s_client -connect <server IP>:443 -servername <hostname> -groups X25519MLKEM768 </dev/null
   ```

   `Negotiated TLS1.3 group: X25519MLKEM768` means the server is ready. A handshake failure means it isn't. Cloudflare lists
   [the server software that can](https://developers.cloudflare.com/ssl/post-quantum-cryptography/pqc-support/).
2. Set `post_quantum_origin = "require"` in the stack's `terraform.tfvars`, then plan and apply.
3. If visitors see error 525, a server wasn't ready. Set it back to `"prefer"`. The plan stops, because this weakens
   security, and shows the line to add to `approvals.txt`:

   ```text
   no-post-quantum module.zone.cloudflare_origin_tls_compliance_modes.this  # INC0012345: the web server can't do it yet
   ```

A server that can't be upgraded can sit behind [a tunnel](../examples/zero-trust-networks/README.md) instead. The tunnel is
post-quantum, whatever the server supports.

## See how much of your traffic uses it

- **Dashboard:** open the zone, go to **Analytics** > **HTTP Traffic** and find the **TLS Key Exchange** card.
- **Logs:** `examples/logs` sends `ClientTLSKeyExchangeGroup` and `OriginTLSKeyExchangeGroup` with every request.
- **A rule:** `examples/waf` logs each sign-in that came without it, using `cf.tls_client_key_exchange_group`. Read that log
  before you think of challenging those visitors: old browsers and API clients can't do it yet.

## What keeps it on

`plan_check.py` stops a plan that does any of these, until `approvals.txt` has a `no-post-quantum` line with a reason:

- Turns TLS 1.3 off for a zone or a customer's hostname.
- Stops requiring post-quantum key exchange from your web server, or turns automatic key exchange off.
- Moves a device profile to WireGuard.

## What isn't post-quantum yet

Key exchange protects what's recorded today. Signatures prove who the other end is, and only fail once a quantum computer
exists. Most are still classical.

| What | Today | Your choice |
|---|---|---|
| The certificate your visitors see | Classical. Cloudflare plans to change it, and you'll have nothing to do | None |
| The certificates between Cloudflare and your web server | Classical, unless you bring ML-DSA ones | `examples/mtls` and the trust store in `examples/tls` both take ML-DSA. The server needs OpenSSL 3.5 or later |
| The certificate `cloudflared` checks | Classical. ML-DSA is in beta | `--post-quantum`, on version 2026.12.2 or later |
| SSH host keys and short-lived certificates, and Access tokens | Classical | None |
| DNSSEC | Classical. It isn't on Cloudflare's list | None |

## What we tested, and what we didn't

| Tested | How |
|---|---|
| Terraform and the provider negotiate it | Each connected to a server that accepts only `X25519MLKEM768`, and failed once its own support was switched off |
| The baseline's default settings | Applied to a live Enterprise zone. A second plan showed no change |
| The rule in `examples/waf` | Applied to a live Enterprise zone, for one test hostname, then deleted |
| The origin settings exist on a Free plan | Read from a Free zone, which marks the requirement as editable. Not applied there |

Not applied for real: `post_quantum_origin = "require"`, the custom hostname setting, the device profiles and the two log
fields. They pass the tests against the mock provider. Every fact about another company's service is as measured on the date
above, and can change.
