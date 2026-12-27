# Security

What this project protects, how, and what's left for you to do. Read it before you connect it to a production account.

## Where secrets live

| Secret | Where it belongs | Where it must never be |
|---|---|---|
| Cloudflare API tokens, R2 keys | Your vault or your pipeline's secret store | A file, a command line or a chat |
| Values you pass to a resource, such as a client secret | `TF_VAR_<name>` in the environment. The variable is marked `sensitive` | `terraform.tfvars` |
| State | A private bucket, or HCP Terraform | Git, or a build artifact |
| Plan files | Nowhere. The tools delete them after each run | A build artifact |

**State holds secrets in plain text.** `sensitive` hides a value on the screen, not in state. If Terraform creates a token, a
tunnel or a certificate key, its value is in there. So treat "can read the state" as "has those secrets", and create what you
can outside Terraform. Each example says which of its secrets end up in state.

## Who can do what

| Who | Can | Can't |
|---|---|---|
| Someone who proposes a change | Push a branch, and see its plan | Use the write credentials |
| A reviewer | Approve the code | Approve their own change, if you set the branch rules |
| An approver | Let one exact plan run | Change that plan |
| The plan job | Read Cloudflare and the state | Change anything |
| The apply job | Apply the plan that was approved | Apply a different one |

`new-project.py` writes the pipeline. The rules about people live in your Git and CI systems, so you have to turn them on.
[Protect it](05-pipelines.md#protect-it) lists them.

## What a plan is checked for

`tools/plan_check.py` reads every plan before it can be applied. These stop it, until `approvals.txt` has a line with the reason:

| Rule | Stops a plan that |
|---|---|
| `remove` | Deletes something |
| `replace` | Deletes something and makes it again |
| `forget` | Stops managing something, and leaves it in Cloudflare |
| `remove-rule` | Deletes or turns off a firewall or Gateway rule, stops it blocking or sets managed rules to only log. Terraform itself shows this only as a small update |
| `weak-tls` | Sets TLS to off or flexible, stops sending visitors to HTTPS or allows TLS 1.0 or 1.1, including on an R2 bucket's own domain and a customer's hostname |
| `no-post-quantum` | Turns TLS 1.3 off, stops requiring post-quantum key exchange from your web server or moves devices to WireGuard. [Post-quantum encryption](post-quantum.md) has the detail |
| `no-dnssec` | Turns DNSSEC off |
| `no-2fa` | Lets members sign in without two-factor authentication |
| `public-access` | Lets anyone through an Access policy, whether it's a policy of its own or written inside an application. That includes Service Auth for everyone, which asks for no sign-in |
| `public-bucket` | Opens an R2 bucket on its public r2.dev address |
| `shorter-lock` | Lets files in a locked R2 bucket be changed or deleted sooner |
| `skip-everything` | Skips security rules for all traffic |
| `endless-token` | Creates an API token that never expires |

An approval names one resource, so it can't cover anything else. If HCP Terraform runs your plans, the policy in
`hcp-terraform/policies` has the same rules.

## What we trust, and how we check it

| Part | Check |
|---|---|
| Terraform and TFLint | Downloaded by version, and refused if the SHA-256 hash is different |
| The Cloudflare provider | Its hashes are in the lock files. The tools won't change a lock file |
| GitHub Actions | Pinned to a full commit, not a tag |
| The Python tools | They use only Python's own library, so there are no packages to trust |

## What this doesn't protect you from

- **Someone with a dashboard role.** They can change anything their role allows. The drift check finds it the next weekday, so
  keep those roles few, and send [audit logs](../examples/logs/README.md) to your SIEM.
- **Someone who controls the pipeline.** Whoever can edit `tools/` or the pipeline on `main` can remove the checks. Guard those
  files with your strictest reviewers.
- **Code in a branch.** The plan job runs what's in the branch with read-only credentials. That's enough to read your settings and
  state, so only trusted people should be able to push.
- **A bad change that was approved.** The checks know the rules above. They can't tell whether a DNS record points at the wrong
  server. The reviewer has to.
- **Someone who can edit the backup bucket.** The lock stops every R2 key, but a person or token with **Workers R2 Storage:
  Edit** can take it off, and then delete the backups. Give that to one or two people, and never to the pipeline.
- **Losing the account.** With state in R2, the state goes with it. Keep a copy elsewhere if that matters to you.

## Before you go live

- [ ] Each account has two sets of credentials, and all of them have an end date.
- [ ] `main` is protected, and nobody can approve their own change.
- [ ] `CODEOWNERS` has your own teams in it.
- [ ] The state buckets are private, and few people hold a key.
- [ ] The pipeline's tokens have **Workers R2 Storage: Read**, not Edit.
- [ ] Two-factor authentication is on for every member, and there are few Super Administrators.
- [ ] Audit logs go to your SIEM.
- [ ] You've tested your web servers for [post-quantum key exchange](post-quantum.md#require-it-from-your-web-server), and
      required it where they pass.
- [ ] The drift check runs, and someone sees it when it fails.
- [ ] You've restored a state backup once, in an account that isn't production.
- [ ] You've tried the break-glass sign-in.

To report a problem in this project, read [SECURITY.md](../SECURITY.md).
