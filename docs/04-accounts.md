# Organise accounts and teams

Split your Terraform into small stacks. A stack is a folder with its own state. Whoever changes one can't damage another,
and each team can approve its own.

## The layout

This is what `--template multi-account` gives you:

```text
accounts/
  production/
    backend.hcl            where this account keeps its state
    state/                 the state buckets
    account/               members, alerts and audit logs
    zero-trust/            Access and Gateway
    zones/example.com/     one domain: DNS, TLS and WAF
  non-production/
    ...the same
modules/                   secure defaults that every account shares
```

| Question | What we suggest |
|---|---|
| One account, or many? | Separate production from the rest. An account API token reaches only its own account, so this is the strongest wall you have |
| One stack for each what? | One for each team that approves changes. A domain, a Zero Trust setup and the account's own settings are good places to start |
| When should I split a stack? | When a plan takes more than a few minutes, or two teams keep waiting for each other |
| Where does shared code go? | In `modules/`, once two stacks need the same thing |

Don't use Terraform workspaces to separate production from non-production. It's too easy to be in the wrong one, and the
folder doesn't show which one you're in.

## Add a domain

1. Copy the closest stack. This also gives the copy a state of its own:

   ```bash
   python3 tools/stack.py new accounts/production/zones/example.org --from accounts/production/zones/example.com
   ```

2. In its `terraform.tfvars`, put in the domain and its records.
3. Run `python3 tools/stack.py check`, then open a pull request.

If the domain is already on Cloudflare, [bring it in](03-existing.md) instead. With HCP Terraform, apply the `hcp-terraform`
folder again, which creates the workspace.

If you copy a folder by hand and leave its state name as it was, the tools stop and tell you. Two stacks with one state would
delete each other's resources.

## Add an account

1. Copy `accounts/non-production` to a folder named after the new account. Leave out `backend.hcl`.
2. Change the key in every `backend.tf`, and the account ID in every `terraform.tfvars`. The tools stop if two accounts have the
   same ID.
3. Set up its state with `python3 tools/first_run.py accounts/<account>`.
4. Add a job for it to the pipeline, and give it [credentials of its own](05-pipelines.md#give-the-pipeline-its-credentials).
5. If the account already has things in it, [bring them in](03-existing.md) before you apply anything.

With HCP Terraform, replace step 3 with an apply of the `hcp-terraform` folder.

## Give each team its own part

`CODEOWNERS` decides who must approve a change to each folder. For example:

```text
/accounts/*/zones/              @example/network-team
/accounts/*/zones/*/security.tf @example/security-team
/accounts/*/zero-trust/         @example/identity-team @example/security-team
/modules/                       @example/platform-leads
approvals.txt                   @example/platform-leads
```

When a file matches more than one line, the last one decides. So keep `approvals.txt` at the end, or a team can approve its own
deletions.

The pipeline, `tools/` and `modules/` can affect every account, so give those to the fewest people.

## Share rules between accounts

| To share | Use |
|---|---|
| The same settings in many stacks | A module in `modules/`. A change to it shows up in the plan of every stack that uses it |
| The same WAF rules on many zones in one account | [Account-level WAF](../examples/waf-account/README.md) |
| The same WAF rules in many accounts | [Organizations](../examples/organization/README.md), if your contract includes it |
| One value from another stack, such as a zone ID | A variable. Look it up once and put it in `terraform.tfvars` |

We don't read one stack's state from another. That would need a key that can read all of the other stack's secrets.

## Many repositories

One repository is simplest. If your company wants one for each team, keep `modules/` in its own repository and use a fixed
version of it:

```hcl
module "zone" {
  source = "git::https://git.example.com/platform/cloudflare-modules.git//zone-baseline?ref=v1.2.0"
}
```

Each repository then needs its own copy of `tools/` and the pipeline.

Next: [set up the pipeline](05-pipelines.md).
