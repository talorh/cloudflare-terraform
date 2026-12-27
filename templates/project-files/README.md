<!-- if this-repository -->
> **This is the template for a new project's README.** `new-project.py` keeps the parts that match your choices, so it
> reads oddly here. To start, read the [main README](../../README.md).

<!-- end -->
# Our Cloudflare configuration

Terraform manages our Cloudflare account from this folder. To change something, edit a file, open a pull request, and
have someone approve it.

| Folder | What's in it |
|---|---|
<!-- if single-account -->
| `accounts/main/website` | Your domain: DNS records, secure defaults and firewall rules |
<!-- end -->
<!-- if multi-account -->
| `accounts/<account>/account` | Members, two-factor authentication, alerts and audit logs |
| `accounts/<account>/zero-trust` | Access and Gateway policies |
| `accounts/<account>/zones/<domain>` | One domain: DNS, TLS and firewall rules |
<!-- end -->
<!-- if r2 -->
| `accounts/<account>/state` | The R2 bucket that remembers what Terraform made |
<!-- end -->
<!-- if hcp -->
| `hcp-terraform` | Sets up HCP Terraform: workspaces, teams, tokens and policies |
<!-- end -->
| `modules` | The secure defaults that those folders share |
| `discover` | Finds what already exists in Cloudflare and writes the Terraform for it |
| `tools` | The commands below. The pipeline uses the same ones |

Each folder with a `backend.tf` file is a **stack**. It has its own state, so a mistake in one can't touch another.

## Set it up

You need [Terraform](https://developer.hashicorp.com/terraform/install) 1.11 or later, Python 3.9 or later, and Git. Run
every command from this folder. On Windows, type `py` wherever you see `python3`.

### 1. Put in your account ID

Run `git init`. Then put your account ID in every `terraform.tfvars` file under `accounts/`. Nothing secret goes in these
files.

To find your account ID, open the [Cloudflare dashboard](https://dash.cloudflare.com/?to=/:account/home), select the
menu next to the account name, and choose **Copy account ID**.
<!-- if r2 -->

In `state/terraform.tfvars`, also choose a name for the bucket that will hold the state.
<!-- end -->
<!-- if multi-account -->

There are two accounts here, `production` and `non-production`. Do every step in `non-production` first.
<!-- end -->

### 2. Make an API token

Open [Account API tokens](https://dash.cloudflare.com/?to=/:account/api-tokens) and choose **Create Token**. Give it an
end date and only these permissions, all set to **Edit**:

| Where it's used | Account permissions | Zone permissions |
|---|---|---|
<!-- if r2 -->
| `state` | Workers R2 Storage | |
<!-- end -->
<!-- if single-account -->
| `website` | | Zone, Zone Settings, DNS, Zone WAF |
<!-- end -->
<!-- if multi-account -->
| `account` | Account Settings, Notifications, Logs | |
| `zero-trust` | Access: Apps and Policies; Access: Groups; Zero Trust | |
| `zones` | | Zone, Zone Settings, DNS, Zone WAF |
<!-- end -->

Then give it to your shell. Don't save it in a file here.

```bash
export CLOUDFLARE_API_TOKEN=...
```

This token is for you, on your own machine. The pipeline gets tokens of its own in step 6.
<!-- if multi-account -->
A token reaches one account, so make one for each.
<!-- end -->

### 3. Choose a home for state

State is how Terraform remembers what it made. It can hold secrets, so it must stay private.

<!-- if r2 -->
Yours goes in a private R2 bucket, with a locked backup bucket beside it. Run this once for each account:

```bash
python3 tools/first_run.py accounts/main  <!-- only: single-account -->
python3 tools/first_run.py accounts/non-production  <!-- only: multi-account -->
```

It shows you what it will create and asks first. Halfway through, it tells you how to make the R2 key it needs. If it
stops, run it again and it carries on.
<!-- end -->
<!-- if hcp -->
Yours goes in HCP Terraform (Terraform Cloud). Follow [hcp-terraform/README.md](hcp-terraform/README.md) once. It creates
a workspace for each stack, and sets who can approve changes.
<!-- end -->
<!-- if single-account -->

### 4. Add your domain

`plan` only shows what would change. `apply` shows it again, and does nothing until you type `yes`.

**If the domain is already on Cloudflare,** let the tool read it. Don't type its records in.

```bash
python3 discover/discover.py find --account-id <your account ID>
python3 discover/discover.py generate discovered/zones/<your domain>
```

`find` only reads. `generate` writes the Terraform, and should end with `0 that would change something`. If it says
anything else, [discover/README.md](discover/README.md) explains what to do. Then make the folder a stack, and record
what's there:

```bash
python3 tools/stack.py new accounts/main/zones/<your domain> --from discovered/zones/<your domain>
python3 tools/stack.py plan accounts/main/zones/<your domain>
python3 tools/stack.py apply accounts/main/zones/<your domain>
```

The plan must show only imports, and any update that `generate` called harmless. Applying it changes nothing in
Cloudflare. Afterwards, delete `imports.tf` from the new stack. Also delete the `accounts/main/website` folder, which is
only for a domain that's new.

`discovered/account` holds everything outside your domains, such as Workers and R2 buckets. Bring it in the same way,
as `accounts/main/account`, when you want Terraform to manage those too.

Discovery leaves out settings that are still at Cloudflare's default.
[Pin the ones you rely on](discover/README.md#pin-the-defaults-you-rely-on), such as post-quantum key exchange.

**If the domain is new to Cloudflare,** put it and its DNS records in `accounts/main/website/terraform.tfvars`. Read
[modules/zone-baseline/README.md](modules/zone-baseline/README.md) first. It turns on strict TLS, which needs a valid
certificate on your web server. It also uses post-quantum key exchange with that server when the server can, and
`post_quantum_origin = "require"` refuses a server that can't.

```bash
python3 tools/stack.py plan accounts/main/website
python3 tools/stack.py apply accounts/main/website
```

Then go to the company where you bought the domain, and set the name servers and the DS record there. The outputs show
both.
<!-- end -->
<!-- if multi-account -->

### 4. Take over what you have

`plan` only shows what would change. `apply` shows it again, and does nothing until you type `yes`.

**The account.** `accounts/<account>/account` takes over the account, makes two-factor authentication compulsory, and
sets up members and alerts. Before you apply it:

- Put the account's name in `terraform.tfvars`, exactly as the dashboard shows it. Another name would rename the account.
- Put in your own alert addresses.
- Leave `members` empty to start with. Terraform then leaves the people who are already there alone.
- Check that every member already has two-factor authentication. Anyone without it is locked out until they set it up.

```bash
python3 tools/stack.py plan accounts/non-production/account
python3 tools/stack.py apply accounts/non-production/account
```

**A domain that's already on Cloudflare.** Let the tool read it. Don't type its records in.

```bash
python3 discover/discover.py find --account-id <your account ID>
python3 discover/discover.py generate discovered/zones/<your domain>
```

`find` only reads. `generate` writes the Terraform, and should end with `0 that would change something`. If it says
anything else, [discover/README.md](discover/README.md) explains what to do. Then make the folder a stack, and record
what's there:

```bash
python3 tools/stack.py new accounts/non-production/zones/<your domain> --from discovered/zones/<your domain>
python3 tools/stack.py plan accounts/non-production/zones/<your domain>
python3 tools/stack.py apply accounts/non-production/zones/<your domain>
```

The plan must show only imports, and any update that `generate` called harmless. Applying it changes nothing in
Cloudflare. Afterwards, delete `imports.tf` from the new stack.

`discovered/account` holds everything outside your domains, such as Workers, R2 buckets and Zero Trust settings. Bring it
in the same way, as `accounts/non-production/existing`. First delete `account.tf` from it, and the import block for the
account in `imports.tf`, because the `account` stack manages that.

Discovery leaves out settings that are still at Cloudflare's default.
[Pin the ones you rely on](discover/README.md#pin-the-defaults-you-rely-on), such as post-quantum key exchange.

**A domain that's new to Cloudflare.** Copy the example stack, then put the domain and its DNS records in the copy's
`terraform.tfvars`. Read [modules/zone-baseline/README.md](modules/zone-baseline/README.md) first. It turns on strict
TLS, which needs a valid certificate on your web server. It also uses post-quantum key exchange with that server when
the server can, and `post_quantum_origin = "require"` refuses a server that can't.

```bash
python3 tools/stack.py new accounts/non-production/zones/<your domain> --from accounts/non-production/zones/example.net
python3 tools/stack.py plan accounts/non-production/zones/<your domain>
python3 tools/stack.py apply accounts/non-production/zones/<your domain>
```

Then go to the company where you bought the domain, and set the name servers and the DS record there. The outputs show
both.

**Zero Trust.** `accounts/<account>/zero-trust` adds a group for your staff, a policy that asks them for a second factor,
and a rule that blocks DNS lookups for known threats. Turn Zero Trust on in the dashboard first, and put your own email
domain in `terraform.tfvars`.

When you're done, delete the example stacks, `zones/example.net` and `zones/example.com`. The pipeline would otherwise
try to add those domains.
<!-- end -->

### 5. Make a change

Edit a file in a stack, such as a DNS record. Then check it, see what it would do and apply it:

```bash
python3 tools/stack.py check
python3 tools/stack.py plan <stack>
python3 tools/stack.py apply <stack>
```

**To add a product,** such as WAF rules, a Worker or Access, copy its example from the repository this project was made
from. The copy is a stack with its own state:

```bash
python3 tools/stack.py new accounts/<account>/waf --from <path to that repository>/examples/waf
```

Read the README that comes with it, put your own values in its `terraform.tfvars`, and delete the files you don't need.
Then check, plan and apply it like any other stack.
<!-- if hcp -->
<!-- if none -->

If HCP Terraform does your runs, open a pull request instead. It plans the change there, and applies it after you merge
and an approver confirms.
<!-- end -->
<!-- end -->
<!-- if github -->

### 6. Turn on the pipeline

After this, nobody needs to run `apply` by hand.

1. In **Settings > Environments**, create two environments for each account: `<account>-plan` and `<account>`.
2. Give both the same secret names. In `<account>-plan` use read-only credentials, and in `<account>` ones that can make
   changes:
   - `CLOUDFLARE_API_TOKEN`
<!-- if r2 -->
   - `R2_ACCESS_KEY_ID` and `R2_SECRET_ACCESS_KEY`

   Leave **Workers R2 Storage** at **Read** in both API tokens. Whoever can edit the buckets can also unlock the backups.
<!-- end -->
<!-- if hcp -->
   - `TF_API_TOKEN`, a team token from HCP Terraform. Also set the repository variable `TF_CLOUD_ORGANIZATION`
<!-- end -->
<!-- if multi-account -->
   - `AUDIT_LOG_DESTINATION`, if you send audit logs to your own storage. Use the same value in both
<!-- end -->
3. On `<account>`, add **Required reviewers**, turn on **Prevent self-review**, and allow only the `main` branch.
4. Protect `main`: require a pull request, the `check` job, and a review from code owners.
5. Put your own teams in `.github/CODEOWNERS`.
<!-- end -->
<!-- if gitlab -->

### 6. Turn on the pipeline

After this, nobody needs to run `apply` by hand.

1. In **Operate > Environments**, create two environments for each account: `<account>-plan` and `<account>`.
2. In **Settings > CI/CD > Variables**, add each secret twice, once for each environment. Mask them. In
   `<account>-plan` use read-only credentials, and in `<account>` ones that can make changes:
   - `CLOUDFLARE_API_TOKEN`
<!-- if r2 -->
   - `R2_ACCESS_KEY_ID` and `R2_SECRET_ACCESS_KEY`

   Leave **Workers R2 Storage** at **Read** in both API tokens. Whoever can edit the buckets can also unlock the backups.
<!-- end -->
<!-- if hcp -->
   - `TF_API_TOKEN`, a team token from HCP Terraform, and `TF_CLOUD_ORGANIZATION`
<!-- end -->
<!-- if multi-account -->
   - `AUDIT_LOG_DESTINATION`, if you send audit logs to your own storage. Use the same value in both
<!-- end -->
3. In **Settings > CI/CD > Protected environments**, protect `<account>` and choose who can deploy. Protect the
   variables of `<account>` too, so that only `main` gets them.
4. Protect the `main` branch, and require approval from code owners. Put your own teams in `CODEOWNERS`.
5. In **Build > Pipeline schedules**, add a weekday schedule on `main`. It looks for changes made outside Terraform.

After a merge, someone starts the `apply` job by hand. When the plan says `No changes`, there's nothing to start.
<!-- end -->
<!-- if azure -->

### 6. Turn on the pipeline

After this, nobody needs to run `apply` by hand.

1. In **Pipelines > Library**, create two variable groups for each account: `cloudflare-<account>-plan` and
   `cloudflare-<account>`.
2. Give both the same secret variables. In the first use read-only credentials, and in the second ones that can make
   changes:
   - `CLOUDFLARE_API_TOKEN`
<!-- if r2 -->
   - `R2_ACCESS_KEY_ID` and `R2_SECRET_ACCESS_KEY`

   Leave **Workers R2 Storage** at **Read** in both API tokens. Whoever can edit the buckets can also unlock the backups.
<!-- end -->
<!-- if hcp -->
   - `TF_API_TOKEN`, a team token from HCP Terraform, and `TF_CLOUD_ORGANIZATION`
<!-- end -->
<!-- if multi-account -->
   - `AUDIT_LOG_DESTINATION`, if you send audit logs to your own storage. Use the same value in both
<!-- end -->
3. In **Pipelines > Environments**, create `<account>` and add the **Approvals**, **Branch control** and **Exclusive
   lock** checks.
4. Create a pipeline from `azure-pipelines.yml`.
5. On `main`, add a branch policy that needs reviewers and a passing build.
<!-- end -->
<!-- if jenkins -->

### 6. Turn on the pipeline

After this, nobody needs to run `apply` by hand.

1. Install the Pipeline, Credentials Binding, Git and Timestamper plugins.
2. Add the credentials that the top of `Jenkinsfile` lists. The ones ending in `-plan` are read-only.
<!-- if multi-account -->
   To send audit logs to your own storage, follow the note in `withKeys`.
<!-- end -->
3. Put your approvers in the group `cloudflare-approvers`.
4. Create a multibranch pipeline for this repository.
5. Protect `main` in your Git server, so that every change needs a review and a passing build.
<!-- end -->

## Every day

| To do this | Run this |
|---|---|
| Check the code, without an account | `python3 tools/stack.py check` |
| See what would change | `python3 tools/stack.py plan <stack>` |
| Apply it from your own machine | `python3 tools/stack.py apply <stack>` |
| Add a stack, from another one, an example or a discovery | `python3 tools/stack.py new <stack> --from <folder>` |
| Find changes made outside Terraform | `python3 tools/stack.py drift` |
<!-- if r2 -->
| Back up the state | `python3 tools/state_backup.py backup accounts/<account>` |
| Put a backup back | `python3 tools/state_backup.py restore accounts/<account> --backup <name>` |
<!-- end -->

## When a plan is stopped

Some changes need a reason on record: deleting something, taking out a firewall rule, or weakening security. The plan
stops and shows you the line it needs. Add it to a file called `approvals.txt` in that stack, with your reason:

```text
remove module.zone.cloudflare_dns_record.this["old_app"]  # CHG0012345: the service was retired
```

Whoever reviews the change then sees the reason beside the code. Take the line out once it has been applied.

## If something goes wrong

- **A change broke something.** Revert the pull request and let the pipeline apply the old version.
- **You must fix it in the dashboard right now.** Do it, then put the same change in the code the same day. The drift
  check lists what's different.
<!-- if r2 -->
- **The state is locked.** If the error says `AccessDenied`, your R2 key can only read, so plan with `tools/stack.py`. Otherwise
  another run is using the state. Wait for it to end. If that run crashed, make sure it's gone, then run
  `terraform force-unlock <lock ID>` in the stack's folder.
- **The state is lost or damaged.** Use `state_backup.py list` and `restore`, then check with `plan`.
<!-- end -->
<!-- if hcp -->
- **The state is wrong.** HCP Terraform keeps every version. Open the workspace, choose **States**, and roll back.
<!-- end -->

<!-- made from -->
