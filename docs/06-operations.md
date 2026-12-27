# Run it day to day

Steps for the jobs that come up after setup. Each one says how to check that it worked.

We last tried the restore, drift and approval steps on 27 December 2026, on a real account with its state in R2. We haven't
rehearsed the others there, so try them in a test account before you need them.

| What happened | Go to |
|---|---|
| The drift check failed | [Deal with drift](#deal-with-drift) |
| A change broke something | [Undo a change](#undo-a-change) |
| It can't wait for the pipeline | [Fix something in an emergency](#fix-something-in-an-emergency) |
| Terraform says the state is locked | [Clear a stuck lock](#clear-a-stuck-lock) |
| The state is gone or wrong | [Put back a lost or damaged state](#put-back-a-lost-or-damaged-state) |
| A token is about to expire, or has leaked | [Change a token or key](#change-a-token-or-key) |
| A new version is out | [Upgrade Terraform or the provider](#upgrade-terraform-or-the-provider) |
| Something should leave Terraform | [Stop managing something](#stop-managing-something) |
| This project has a fix you want | [Take a newer version of the tools](#take-a-newer-version-of-the-tools) |

## Deal with drift

Drift means Cloudflare no longer matches the code, usually because someone changed it in the dashboard.

1. Read the drift job's output. It names each thing that's different.
2. Find out who changed it, and why. The account's
   [audit logs](https://developers.cloudflare.com/fundamentals/account/account-security/review-audit-logs/) show both.
3. If the change was right, put it in the code. If it was wrong, run the pipeline to put things back.

It worked when `python3 tools/stack.py drift` says `0 drifted, 0 couldn't be checked.`

## Undo a change

1. Revert the pull request.
2. Let the pipeline plan it. Check that the plan is the reverse of the bad change.
3. Approve it.

Some things don't come back this way:

- A deleted zone, bucket or database is created again empty. The code protects these with `prevent_destroy`.
- Browsers remember HSTS and permanent redirects after you remove them.
- DNS answers stay cached until their TTL runs out.

## Fix something in an emergency

Sometimes a website is down and the pipeline takes too long, or is broken too.

**Get ready now**

- Give two or three people a break-glass role that can change production. Protect it with a hardware key.
- Send an alert to the team whenever it's used.
- Sign in with it once a quarter, so you know it works.

**When it happens**

1. Tell the team, and say that the pipeline must not apply anything.
2. Fix it in the dashboard. Change as little as you can.
3. Write down what you changed and when.

**The same day**

1. Put the change in the code.
2. Open a pull request, and check that the plan shows no changes. That proves the code matches the fix.
3. Merge it, and start the pipeline again.

If you skip this, the next apply undoes the fix.

## Clear a stuck lock

A lock means another run is using the state, or a run stopped before it could tidy up.

To stop an apply yourself, press Ctrl-C once and wait. `stack.py` lets Terraform finish what it's doing, save the state and take
off the lock. Pressing it twice makes Terraform stop at once, and it can lose track of what it just made. A CI system that
cancels a job may only wait a few seconds, so let an apply finish if you can.

1. Look for `AccessDenied` in the error. If it's there, nothing is stuck: your key can only read. Use `tools/stack.py` to plan.
2. The error shows a lock ID and who made it. Find that run.
3. If it's still going, wait.
4. If it has ended, run `terraform init -backend-config=<path to backend.hcl>` and then `terraform force-unlock <lock ID>` in
   the stack's folder.
5. Plan the stack. Part of the earlier apply may be missing, and the plan shows what's left to do.

Never clear a lock while a run is going. Two applies at once can damage the state.

## Put back a lost or damaged state

This is for state in R2. In HCP Terraform, open the workspace, choose **States**, and roll back.

1. Stop the pipeline.
2. List the copies, and pick the newest one from before the damage:

   ```bash
   python3 tools/state_backup.py list accounts/production --stack accounts/production/account
   ```

3. Put it back. It refuses if a run holds the lock, and it keeps a copy of what's there now:

   ```bash
   python3 tools/state_backup.py restore accounts/production --backup <name from the list>
   ```

4. Plan the stack. An old state doesn't know about newer changes, so the plan may want to create things that already exist.
   [Import those](03-existing.md) before you apply anything.

It worked when the plan shows no changes.

If there's no copy at all, Cloudflare still has everything. [Discover it](03-existing.md) and import it into a new state.

## Change a token or key

1. Create the new one with the same permissions and a new end date.
2. Replace it in your pipeline or vault.
3. Run the drift check, which uses the read-only set. Then apply a small change, which uses the write set.
4. Delete the old one in Cloudflare.

Do this at least once a year, whenever someone who could see it leaves, and straight away if it leaks. If it has leaked, delete
the old one first, then check the audit logs for anything it did.

## Upgrade Terraform or the provider

Do it in a pull request of its own, so that nothing else is in the plan.

**The provider**

1. Read the [release notes](https://github.com/cloudflare/terraform-provider-cloudflare/releases).
2. In each stack, update the lock file for every system you use:

   ```bash
   terraform -chdir=<stack> init -backend=false -upgrade
   terraform -chdir=<stack> providers lock -platform=linux_amd64 -platform=linux_arm64 \
     -platform=darwin_amd64 -platform=darwin_arm64 -platform=windows_amd64
   ```

3. Run `python3 tools/stack.py check`, then plan every stack. Upgrade the account that isn't production first.
4. If a plan shows changes you didn't make, read the release notes again before you apply.

**Terraform itself:** change the version and hashes in `tools/install_tools.py`. Once a newer version has written a state, an
older one may refuse to read it, so upgrade everyone together.

## Stop managing something

To hand something back to the dashboard and keep it in Cloudflare, swap its `resource` block for this:

```hcl
removed {
  from = cloudflare_dns_record.old

  lifecycle {
    destroy = false
  }
}
```

The plan asks for a `forget` line in `approvals.txt`. If you only delete the block, Terraform deletes the real thing.
Settings are the exception.

### Turn a setting off before you remove it

Some types are settings that always exist, such as `cloudflare_zone_setting`, `cloudflare_bot_management` and
`cloudflare_leaked_credential_check`. If you delete one from your code, the plan says `destroy` and the apply succeeds, but
Cloudflare keeps the last value. Argo Smart Routing and Cache Reserve work this way too, so they keep costing money.

1. Set it to off, or to the value you want to leave behind, and apply.
2. Delete the block in the next change.

[Every resource type](coverage.md) marks the ones that work this way.

### Remove a whole stack

Empty it first in one change, and delete its folder in the next. If you delete the folder first, the
pipeline stops, because everything the stack made would stay in Cloudflare with nobody managing it.

## Take a newer version of the tools

Your project is a copy, so it doesn't change when this one does. To take a fix:

1. Get the newest version of this project, and make a fresh project beside yours with the same choices. The last lines of your
   README show which ones you made:

   ```bash
   python3 new-project.py ../fresh --template single-account --ci github --state r2
   ```

2. Copy `tools/` and `discover/` over your own. You don't edit those, so nothing of yours is lost.
3. Compare the rest, and take what you want: `diff -ru ../fresh/modules modules`, and the same for the pipeline files.
4. Run `python3 tools/stack.py check`, and open a pull request like any other change.

It worked when the plans in that pull request show no changes.
