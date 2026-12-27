# Controls and evidence

For security, risk and audit teams. This shows which control each part of the project supports, and what you can show as
evidence.

Using this doesn't make you compliant with any standard. It covers how Cloudflare gets configured, and only when the settings
in [Protect it](05-pipelines.md#protect-it) are on. The control numbers are our reading of NIST SP 800-53 Rev. 5, which most
other standards can be mapped to. Have your own team confirm them.

## How changes are made

| What you need to show | How it's done | Evidence | NIST |
|---|---|---|---|
| There's an approved baseline | The code in `accounts/` and `modules/` | The Git history of `main` | CM-2, CM-6 |
| Changes are reviewed and approved | Pull request, then an approval of one exact plan | Pull request, approval, and the apply record with its fingerprint | CM-3 |
| Nobody approves their own change | Branch rules and protected environments | Your Git and CI settings | AC-5 |
| Only the pipeline can make changes | Write credentials exist only in the apply job | The token list in Cloudflare, and the CI secret settings | CM-5, AC-6 |
| Risky changes have a reason | `approvals.txt` | The reason is in Git and in the apply record | CM-3, CM-4 |
| Changes are tested first | `stack.py check`, and an account that isn't production | Pipeline logs | CM-4, SA-11 |
| Unapproved changes are found | The weekday drift check | Its run history | CM-3, SI-7 |
| You know what you have | State, and the discovery report | `REPORT.md`, `terraform state list` | CM-8 |

## Access and secrets

| What you need to show | How it's done | Evidence | NIST |
|---|---|---|---|
| Members have only the roles they need | `members` in the `account` stack | The code, and the member list in Cloudflare | AC-2, AC-6 |
| Two-factor authentication is required | `enforce_twofactor`, and a plan that turns it off is stopped | The account settings | IA-2(1) |
| Automated accounts are limited | One token for each account and job, with an end date | The token list in Cloudflare | IA-5, AC-6 |
| Secrets stay out of code | Environment variables, and a `.gitignore` that covers state and plans | The repository, and your secret scanner | IA-5(7) |

## Logs and recovery

| What you need to show | How it's done | Evidence | NIST |
|---|---|---|---|
| Actions are logged | Cloudflare audit logs, sent to your storage | The logs in your SIEM | AU-2, AU-12 |
| Logs are protected from changes | A bucket lock on the place they go. It stops every R2 key, but not someone who can edit the bucket | The bucket's lock rule, and the list of who has **Workers R2 Storage: Edit** | AU-9 |
| Logs are kept long enough | Retention on that storage | The retention setting. Many standards ask for 12 months | AU-11 |
| State can be recovered | A locked backup before and after each apply | `state_backup.py list`, and a dated restore test | CP-9, CP-10 |

## Protection of your websites

| What you need to show | How it's done | Evidence | NIST |
|---|---|---|---|
| Traffic is encrypted | [Strict TLS, TLS 1.2 or later, HSTS](../examples/zone/README.md) | Zone settings, or an outside TLS scan | SC-8 |
| Recorded traffic can't be decrypted later | [Post-quantum key exchange](post-quantum.md), and a plan that turns it off is stopped | The **TLS Key Exchange** card, or the two fields in your HTTP logs | SC-8, SC-13 |
| Public web apps are protected | [Managed and custom WAF rules](../examples/waf/README.md) | The rulesets, and security events | SC-7, SI-4 |
| Scripts on payment pages are controlled | [Client-side security](../examples/waf/README.md) | The policy and its alerts | SI-7 |
| Private apps need a sign-in | [Access](../examples/zero-trust-access/README.md) | Access policies and logs | AC-3, IA-2 |

## What an apply record looks like

The pipeline writes one for each stack it changes. It names what changed, and never holds a value.

```json
{
  "stack": "accounts/production/account",
  "outcome": "applied",
  "started": "2026-12-27T04:00:52+00:00",
  "finished": "2026-12-27T04:00:54+00:00",
  "commit": "c7c3f0ff00962bcfac5525840eaee84b2ceaece8",
  "run": "https://ci.example.com/runs/1234",
  "started_by": "example-user",
  "fingerprint": "4df916acb25b7f373489ab465d6dd3d4d8ceab2861cee9ffb6ea9dbc8d0a0595",
  "counts": { "import": 0, "add": 0, "change": 0, "destroy": 1 },
  "changes": { "Deleted": ["`cloudflare_dns_record.old`"] },
  "approvals": { "remove cloudflare_dns_record.old": "CHG0012345: the service was retired" }
}
```

`outcome` is one of these:

| Outcome | What it means |
|---|---|
| `applied` | Terraform finished without an error |
| `failed` | Terraform stopped with an error. Some of the changes may have been made |
| `interrupted` | Someone stopped the run. Some of the changes may have been made |
| `nothing to do` | The stack was approved, but an earlier try had already applied it |

`started_by` is who started the run. Who approved it is in your CI system, except in Jenkins, where `started_by` is the
approver.

## Gaps you need to fill

- **Keeping records.** The records follow your CI system's retention. [Send them to your log store](05-pipelines.md#keep-the-records)
  if you need them for longer.
- **Reviewing access.** Nothing here reminds you to review members and tokens. Put it in your calendar.
- **Restore tests.** Do one on a schedule, and write down the date.
