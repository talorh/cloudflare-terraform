# Bring in what already exists

If you already use Cloudflare, start here. `discover.py` finds what you have and writes the Terraform for it. It only reads,
so it can't change or break anything.

## 1. Give it a token that can read

Create an account API token from the **Read all resources** template, with an end date a few days away. What the token can't
read, the tool can't find, and its report tells you so.

```bash
export CLOUDFLARE_API_TOKEN=...
```

If you're signed in to the [`cf` command](https://developers.cloudflare.com/cf/), you can skip this. The tool uses that
login when there's no token.

## 2. Find what's there

```bash
python3 discover/discover.py find --account-id <account_id>
```

This writes a folder for the account and one for each zone:

```text
discovered/
  account/              everything outside your domains, such as Workers, R2 buckets and Zero Trust
  zones/example.com/    one domain: its settings, DNS records and rules
```

In a large account, take one piece at a time:

| To look at | Add |
|---|---|
| One domain | `--zones-only --zone example.com` |
| Only the account | `--account-only` |
| Some resource types | `--only dns_record,ruleset` |
| Everything except some types | `--skip dns_record` |

## 3. Read the report

Open `REPORT.md` in each folder. Look at **What it couldn't read** first, because something may exist there that's missing
from the rest. Fix the token, then run `find` again with `--force`.

## 4. Write the Terraform

```bash
python3 discover/discover.py generate discovered/zones/example.com
```

It writes a file for each resource type, then compares them with Cloudflare. You want to see this:

```text
41 to import, 0 that would change something
Safe to apply: it only records what exists, and changes nothing in Cloudflare.
```

If something would change, it says what. Edit the code until it matches what's really there, then check again:

```bash
python3 discover/discover.py check discovered/zones/example.com
```

## 5. Make it a stack

`generate` ends by printing this command. It copies the folder into your project and gives it a state of its own:

```bash
python3 tools/stack.py new accounts/main/zones/example.com --from discovered/zones/example.com
```

The new stack keeps its state where the other stacks in that account do, and uses the same provider version.

Don't manage the same thing in two stacks. If your project already has a stack for that domain from its template, delete
that one. Discovery leaves out the buckets that hold your state, because the `state` stack already manages them.

## 6. Import it

```bash
python3 tools/stack.py plan accounts/main/zones/example.com
python3 tools/stack.py apply accounts/main/zones/example.com
```

The plan must show only imports, and any update that `generate` called harmless. If it shows anything else added, changed or
deleted, stop and go back to step 4.

Afterwards, delete `imports.tf` from the stack. Delete the whole `discovered` folder too. Its files hold your real settings,
so Git ignores that folder.

## 7. Tidy up later

The generated code is correct but plain. Improve it in small changes, each with a plan that shows no changes in Cloudflare:

- Give resources better names, with a [`moved` block](https://developer.hashicorp.com/terraform/language/modules/develop/refactoring)
  for each one. Without it, Terraform deletes the old one and creates another.
- Put DNS records in one `for_each` map, as the [dns example](../examples/dns/README.md) does.
- Compare your settings with the [zone](../examples/zone/README.md) and [waf](../examples/waf/README.md) examples, and close the
  gaps one at a time.

## Stop people changing it by hand

Once a stack is in Terraform, a change in the dashboard gets undone by the next apply. Tell the team first. Then give most
people a read-only role, and keep [a way in for emergencies](06-operations.md#fix-something-in-an-emergency).

## What it can't bring in

- **Secrets.** Cloudflare never returns them, so the code has a variable for you to set.
- **Types that Terraform can't import**, such as a zone's DNS settings. The report lists them. Copy the current values into the
  code by hand, because the first apply overwrites what's there.
- **Billing.** It's left out on purpose, so nobody changes a bill by accident.

[Every resource type](coverage.md) says which ones discovery can find.

Next: [organise accounts and teams](04-accounts.md).
