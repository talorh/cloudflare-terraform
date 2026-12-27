# Find what already exists

`discover.py` reads a Cloudflare account and writes Terraform that matches it. It never changes anything in Cloudflare.

```bash
export CLOUDFLARE_API_TOKEN=...            # a token that can read
python3 discover/discover.py find --account-id <account_id>
python3 discover/discover.py generate discovered/account
```

| Command | What it does |
|---|---|
| `find` | Lists what exists, and writes import blocks and a report |
| `generate` | Writes the Terraform for those import blocks, and checks it against Cloudflare |
| `check` | Says whether a plan would only import, or would change something |

What to do with the result:

1. Read `REPORT.md` in each folder. It lists anything the token couldn't read. To run `find` again, add `--force`. It deletes
   what the earlier run wrote, and refuses a folder that holds anything else.
2. Make the folder a stack. `generate` prints the command with your own names in it:

   ```bash
   python3 tools/stack.py new accounts/<account>/zones/example.com --from discovered/zones/example.com
   ```

3. Run `python3 tools/stack.py plan <stack>`. It must show only imports.
4. Apply it, which changes nothing in Cloudflare. Then delete `imports.tf` from the stack.

## Pin the defaults you rely on

Discovery leaves out every setting that is still at Cloudflare's default. Nothing then stops someone changing it in the
dashboard, and the drift check won't see it. So add the ones you rely on to the new stack. These three keep post-quantum
key exchange on, with visitors and with your web server:

```hcl
resource "cloudflare_zone_setting" "tls_1_3" {
  zone_id    = var.zone_id
  setting_id = "tls_1_3"
  value      = "on" # Keep "zrt" if the plan shows that value now. It is TLS 1.3 with 0-RTT.
}

resource "cloudflare_zone_auto_origin_tls_kex" "this" {
  zone_id = var.zone_id
  enabled = true
}

# ["pqh"] makes Cloudflare refuse a web server that can't do it. Test the server first.
resource "cloudflare_origin_tls_compliance_modes" "this" {
  zone_id = var.zone_id
  value   = []
}
```

Leave out any that the stack already has. `modules/zone-baseline/README.md` has the test for your web server.

## When it says something would change

`generate` and `check` end with a count, such as `41 to import, 2 that would change something`. Anything other than 0 means
the code doesn't quite match what's in Cloudflare, and applying it would change your settings.

- Under **Needs a decision**, it shows each attribute with the value Cloudflare has and the value the code would set.
- Edit the code until it matches what Cloudflare has. Then run `python3 discover/discover.py check <folder>` again.
- Sometimes it can't match, because the provider adds a value of its own. Leave that object out: delete its `resource` block
  and its `import` block. It stays as it is in Cloudflare, and you can bring it in later.
- A line that says `careful` is about a secret. Cloudflare never shows secrets, so the update could clear it. Leave the
  object out, or put the real secret in the code through a variable marked `sensitive`.
- **Harmless** updates are ones the provider always makes after an import. Each sends Cloudflare a value it already has. A
  plan shows them as changes, and the apply needs a token that can write those types.

`catalogue.json` lists where each resource type lives in the Cloudflare API, and how to write its import ID.
