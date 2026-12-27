# Set up the pipeline

A pipeline runs Terraform for you, so nobody needs write access on their own machine. `new-project.py` writes one for GitHub
Actions, GitLab CI/CD, Azure Pipelines or Jenkins. They all do the same thing.

## What happens to a change

| When | What runs | Credentials |
|---|---|---|
| Someone opens a pull request | Format, validation, tests, and a plan of each stack that changed | Read-only |
| It's merged | A fresh plan. GitHub and Jenkins plan what changed since the last run that worked, and GitLab and Azure plan every stack | Read-only |
| An approver says yes | The state is backed up. The same plan is applied, and then checked again | Write |
| Every weekday | A search for changes made outside Terraform | Read-only |

**The approval covers one exact plan.** The plan step writes a fingerprint of what it would do. The apply step makes its own
plan, and stops if the fingerprint is different. We don't store the plan itself, because a plan file can hold secrets.

**If an apply fails partway, run the same job again.** It skips the stacks that are done. If the one that failed made some of
its changes, its plan is different now, so the job stops. Start a new run and approve that plan.

**Some plans stop until there's a reason.** That covers deleting something, taking out a firewall rule or weakening security.
Someone adds a line to `approvals.txt` in the same pull request, so the reviewer sees the reason beside the change:

```text
remove module.zone.cloudflare_dns_record.this["old_app"]  # CHG0012345: the service was retired
```

[The full list of rules](security.md#what-a-plan-is-checked-for) is in the security page.

## Give the pipeline its credentials

Each account needs two sets. Reviewers see plans made with the read-only set, and only an approved apply can use the other.

| Secret | `<account>-plan` | `<account>` |
|---|---|---|
| `CLOUDFLARE_API_TOKEN` | An account API token that can only read | One that can write |
| `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` | **Object Read only**, on the state bucket | **Object Read & Write**, on the state and backup buckets |
| `TF_API_TOKEN`, with HCP Terraform | The plan team's token | The apply team's token |

With state in R2, leave **Workers R2 Storage** at **Read** in both API tokens. Only `first_run.py` needs to edit buckets, and
someone runs that by hand. If a change to the state buckets ever comes up, the same person applies it from their own machine.

The README in your project shows where each one goes in your system.

If your pipeline can fetch secrets from a vault, do that instead of storing them. Fetch them in the job that uses them, and
put them in the same environment variables.

### Pass a secret to Terraform

Some resources need a secret of their own, such as a client secret or the place audit logs go. Terraform reads it from an
environment variable called `TF_VAR_<variable name>`. Give the plan job and the apply job the same value, or the apply stops
because its plan is different.

The multi-account template already does this for `AUDIT_LOG_DESTINATION`. Copy how your pipeline handles that one:

| System | Where to add it |
|---|---|
| GitHub Actions | A secret in both environments, and a line under `env:` in the plan, apply and drift steps |
| GitLab CI/CD | A variable in both environments, and an `export` line in `before_script` |
| Azure Pipelines | A secret variable in both groups, and a line under `env:` in the plan, apply and drift steps |
| Jenkins | A secret text credential, and a line in `withKeys` |

## Use the automation you already have

Any system that can run Python can do this. The pipelines are short, because the work is in `tools/stack.py`:

```bash
python3 tools/install_tools.py .bin && export PATH="$PWD/.bin:$PATH"
python3 tools/stack.py check
python3 tools/stack.py plan  --only accounts/production --changed-since origin/main --fingerprints approved.json
# Your system asks a person here. Keep approved.json between the two steps.
python3 tools/state_backup.py backup accounts/production
python3 tools/stack.py apply --only accounts/production --approved approved.json --record records
```

| You have | Do this |
|---|---|
| A change system, such as ServiceNow | Ask for the change number in the approval step, and write it in `approvals.txt` when a plan needs a reason |
| Ansible Automation Platform | Run those commands as two job templates in a workflow, with an approval node between them |
| A pipeline that already runs Terraform | Keep it. Add `tools/plan_check.py` after the plan: `terraform show -json plan.tfplan \| python3 tools/plan_check.py` |
| A bigger repository that this is one folder of | Run those commands from that folder. The pipeline file goes where your system looks for it |
| Atlantis, Spacelift or similar | Use the stacks as they are, and run `tools/plan_check.py` as a custom check |
| Open Policy Agent | Use `hcp-terraform/policies/cloudflare.rego`. It has the same rules |

Set `RUN_URL` and `RUN_ACTOR` before the apply, and the record will show where it ran and who started it.

## Keep the records

Every apply writes a small file that says what changed, who started it, which commit it came from, the fingerprint, and the
reasons given. It holds no values, so it's safe to keep. [Controls and evidence](controls.md#what-an-apply-record-looks-like)
shows one.

GitHub and GitLab keep these for 90 days. Azure and Jenkins follow your own retention settings. If you need them for longer,
copy the `records` folder to your log store as the last step of the apply job.

## Protect it

These settings matter as much as the pipeline file. Without them, someone can go around it.

- Nobody pushes to `main` directly. Every change needs a review from a code owner and a passing check.
- Only `main` can use the write credentials.
- The person who wrote a change can't be the one who approves it.
- A small group owns `tools/`, `modules/`, `approvals.txt` and the pipeline files.
- Pull requests from forks get no credentials.

Anyone who can push a branch can run code with the read-only credentials, because the pipeline runs what's in the branch. Give
push access only to people who may read your Cloudflare settings and state.

Next: [run it day to day](06-operations.md).
