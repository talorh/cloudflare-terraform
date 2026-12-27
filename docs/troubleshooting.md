# Troubleshooting

Find the message you see. If it isn't here, run the command again with `TF_LOG=DEBUG` and read the last request. Don't share that
output without checking it, because it can hold secrets.

## Signing in

| Message | Why | Fix |
|---|---|---|
| `Authentication error (10000)`, or `403` | The token is missing a permission, or belongs to another account | Compare it with the table in the example's README. Check it with the [verify command](01-provider.md#3-give-the-token-to-terraform) |
| `Invalid request headers (6003)` | The token has a space, a line break or a missing character | Paste it again |
| A new token doesn't work from the pipeline | It has an IP address filter | Add the pipeline's address, or take the filter off |
| Page Rules fail with an account API token | Page Rules don't accept them | Use a user API token, or move to [rules](../examples/rules/README.md) |

## State

| Message | Why | Fix |
|---|---|---|
| `No valid credential sources found` | The R2 key isn't in your shell | Set `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` |
| `Error acquiring the state lock`, with `PreconditionFailed` | Another run has the lock, or one crashed | [Clear a stuck lock](06-operations.md#clear-a-stuck-lock) |
| `Error acquiring the state lock`, with `AccessDenied` | Nothing is stuck. Your key can only read, and Terraform tried to lock | Plan with `tools/stack.py`, or add `-lock=false` |
| `ObjectLockedByBucketPolicy` | You tried to change or delete a backup, and the bucket lock stopped it | Leave it. R2 deletes old backups by itself |
| `NoSuchBucket` | The name or address in `backend.hcl` is wrong. A bucket in a jurisdiction has its own address | [Check the address](02-state.md#do-it-by-hand) |
| `Backend configuration changed` | `backend.tf` or `backend.hcl` was edited | If you meant to move state, use `-migrate-state`. If not, use `-reconfigure` |
| `both keep their state in` | You copied a stack and didn't change its key | Give the new one its own key in `backend.tf` |
| `is empty, but ... has backups` | The state was deleted | [Put it back](06-operations.md#put-back-a-lost-or-damaged-state). Don't apply first |

## Planning

| What you see | Why | Fix |
|---|---|---|
| `missing required app_id parameter`, `dataset_id` or `live_input_identifier` | Provider 5.30 can't read a Realtime app, a DLP dataset or a Stream live input after making it | Take it out of state with `terraform state rm`, and manage it in the dashboard |
| Terraform wants to create something that already exists | It isn't in state | [Import it](03-existing.md) |
| It wants to create your domain, or the apply says the zone `already exists` | The domain is on Cloudflare, and the stack is for a new one | [Bring it in](03-existing.md), and delete the stack that would create it |
| `Put the real name of your account in terraform.tfvars` | The example name is still there, and applying it would rename your account | Copy the name from the dashboard |
| `couldn't tell what to call the state` | The stack you copied doesn't name its state after its folder | Copy the folder by hand, and give `backend.tf` a key that no other stack uses |
| It deletes and creates a record you only renamed | The key or the resource name changed | Add a `moved` block |
| It shows a change every time | Cloudflare returns the value in another form | Write the value the way the plan shows it on the left. If that doesn't help, search the [provider's issues](https://github.com/cloudflare/terraform-provider-cloudflare/issues) |
| `Unsupported block type` | The code is for version 4 of the provider | Version 5 uses `rules = [{ ... }]`. Follow [Cloudflare's upgrade guide](https://developers.cloudflare.com/terraform/) |
| `Stopped: not approved` | The plan removes or weakens something | [Give a reason](05-pipelines.md#what-happens-to-a-change), if it's meant to |
| `isn't the plan that was approved` | Something changed after the approval, or an earlier try made part of the change | Start a new run, and approve the new plan |

## Applying

| Message | Why | Fix |
|---|---|---|
| `A similar configuration with rules already exists` | The zone has a ruleset for that phase | Import it, and add your rules to it |
| `401` or `403` with a token you've just made | A new token takes up to a minute to work everywhere | Wait, then apply again |
| `infrequent access is only available as a private beta` | Your account can't use that storage class yet | Ask your account team, or take out the rule |
| `not entitled`, or `not available for your plan` | The product or the action isn't in your plan | Check **Plan** in the example's README, then ask your account team |
| `.force: was cty.False, but now null` | Provider 5.30 fails after it imports a secrets store | Run `terraform state rm` for the store, take it out of the code and use its ID instead |
| `Certificate cannot be deleted while in use` | The provider leaves the hostnames on a client CA when it destroys them | Set `hostnames = []` in `cloudflare_certificate_authorities_hostname_associations`, apply, then destroy |
| `origin address is invalid`, or `no such host`, on a health check | Cloudflare looks the address up when it makes the check | Create the DNS record first, with a public address, then apply again |
| Visitors see error 525 after `post_quantum_origin = "require"` | A web server can't do post-quantum key exchange, and Cloudflare now offers nothing else | Set it back to `"prefer"`, and [test the server](post-quantum.md#require-it-from-your-web-server) before you try again |
| A setting is still on after a destroy | The provider's delete does nothing for settings | [Turn it off before you remove it](06-operations.md#turn-a-setting-off-before-you-remove-it) |
| `Instance cannot be destroyed` | `prevent_destroy` is protecting something with data in it | Check that you really want this. Then take the line out in a change of its own |
| `A rule with this precedence already exists` | Two Gateway rules can't share a number, and rules made in the dashboard use 1000, 2000 and so on | Give your rule a `precedence` that nothing else uses |
| `invalid interval string`, on a DEX test | The interval needs hours, minutes and seconds | Write it as `0h30m0s` |
| `429` or `rate limited` | Too many requests. Cloudflare limits how many each token can make | Wait five minutes. If it keeps happening, split the stack, or run Terraform with `-parallelism=3` |
| It stopped halfway | One resource failed. The ones before it are done and are in state | Fix the cause and apply again. Terraform carries on from there |
| `was interrupted` | Someone pressed Ctrl-C or cancelled the job. Terraform saved its state first | Plan again to see what's left, then apply that |

## Discovery

| What you see | Why | Fix |
|---|---|---|
| Something you have isn't in the result | The token can't read it | Read **What it couldn't read** in `REPORT.md` |
| `already holds a discovery` | You ran `find` before | Add `--force` to start again, which deletes what the earlier run wrote. Or add `--out` for a new folder |
| `wasn't written by this command` | The folder holds something else, such as a stack. `--force` only deletes an earlier discovery | Choose another folder with `--out` |
| `asked for page 2 and got page 1` | Cloudflare didn't return the whole list, so the report would have a gap | Run it again. If it stays, count what the dashboard shows, and add the rest by hand |
| `already has resources` | You ran `generate` before | Run `check` to test that code again. To start over, run `find` with `--force` |
| `that would change something` | Terraform's version of a setting isn't quite what's there | Edit the code until `check` says it's safe |
