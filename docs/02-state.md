# Choose a home for state

State is how Terraform remembers what it made. If you lose it, Terraform forgets your resources and tries to create them
again. It can also hold secrets in plain text, so only a few people should be able to read it.

| Where | Choose it when | Old versions |
|---|---|---|
| **R2** (default) | You want it in your own Cloudflare account, with nothing else to buy | A locked backup bucket, which this project sets up |
| **HCP Terraform** | You already have it, or want its approvals, policies and teams | Built in |
| [Your existing S3, Azure or Google bucket](#use-another-backend) | Your company already keeps Terraform state there | Turn on versioning |
| Your own machine | You're learning | None |

## State in R2

There are two ways. The first does the work for you, and the second shows each step.

### Let the tool do it

You need a Cloudflare token with **Workers R2 Storage: Edit** in `CLOUDFLARE_API_TOKEN`. In your project, run this once for
each account:

```bash
python3 tools/first_run.py accounts/main
```

| Step | What happens |
|---|---|
| 1 | It shows you two private buckets, one for state and one for backups, and asks before it creates them |
| 2 | It writes `accounts/main/backend.hcl`. Commit that file. It has no secrets |
| 3 | It stops, and tells you how to make an R2 key that can use only those two buckets |
| 4 | You run it again. It moves the state into the bucket, checks it, and deletes the copy on your machine |

It's safe to run again if it stops partway.

### Do it by hand

**1. Create two buckets.** In the dashboard, open
[R2 object storage](https://dash.cloudflare.com/?to=/:account/r2/overview) and create `<company>-terraform-state` and
`<company>-terraform-state-backup`. Leave public access off for both. If the data must stay in the EU or the US, choose that
jurisdiction now, because it can't be changed later.

**2. Lock the backups.** Open the backup bucket, then **Settings > Bucket lock rules**, and add a rule that keeps every
object for 90 days. Until then, no R2 key can overwrite or delete a backup.

**3. Create an R2 key.** Open [R2 API tokens](https://dash.cloudflare.com/?to=/:account/r2/api-tokens) and choose
**Create Account API token**. Give it **Object Read & Write** on those two buckets only, and an end date. Then put the two
values in your shell:

```bash
export AWS_ACCESS_KEY_ID=...
export AWS_SECRET_ACCESS_KEY=...
```

They're called `AWS` because Terraform reaches R2 through its S3 backend. Nothing goes to AWS.

**4. Write `backend.hcl`.** One file serves every stack in the account:

```bash
cp accounts/main/backend.hcl.example accounts/main/backend.hcl
```

Change the bucket name, and put your account ID in the address. For a bucket in a jurisdiction, the address is
`https://<account_id>.eu.r2.cloudflarestorage.com`, or `.us.` or `.fedramp.` in the same place.

**5. Name the state.** Each stack has a `backend.tf` with its own key. The templates already have one:

```hcl
terraform {
  backend "s3" {
    key = "accounts/main/website/terraform.tfstate"
  }
}
```

**6. Connect it.**

```bash
terraform -chdir=accounts/main/website init -backend-config=../backend.hcl
```

If the folder already has state on your machine, Terraform offers to copy it. Type `yes`, run `terraform plan`, and check
that it shows no changes. Then delete `terraform.tfstate` and `terraform.tfstate.backup` from the folder.

Because you made the buckets yourself, delete the `accounts/main/state` folder. Terraform doesn't manage them.

### How it stays safe

- **Locking.** `use_lockfile = true` puts a small file beside the state while Terraform changes it, so two applies can't
  overlap.
- **Reading without locking.** A key that can only read can't write the lock. Plans use `-lock=false`, which is safe
  because they change nothing.
- **Backups.** R2 doesn't keep old versions of a file. The pipeline copies the state to the locked bucket before and after
  every apply. [Restore a backup](06-operations.md#put-back-a-lost-or-damaged-state) shows how to use one.
- **The lock on the backups.** It stops every R2 key, even one that can write. It doesn't stop a person or a token with
  **Workers R2 Storage: Edit**, because they can take the rule off. Your pipeline doesn't need that permission after setup, so
  give both of its tokens **Read**.
- **Encryption.** R2 [encrypts everything it stores](https://developers.cloudflare.com/r2/reference/data-security/). Anyone
  with the key can still read it.

Should state live in the account it describes? It's simple, and access to one account never gives access to another. The
cost is that losing the whole account loses its state too. If that worries you, copy the backup bucket to another provider,
or keep state in HCP Terraform.

State travels to R2 with post-quantum key exchange. On 27 December 2026 it didn't to HCP Terraform, whose servers chose the
classical kind. [Post-quantum encryption](post-quantum.md#this-projects-own-connections) says how we measured it.

## State in HCP Terraform

Make your project with `--state hcp`:

```bash
python3 new-project.py ../my-cloudflare --template multi-account --ci github --state hcp
```

Then follow the README in its `hcp-terraform` folder. It creates a workspace for each stack, teams that propose and teams
that approve, and a policy that stops dangerous plans. You can have HCP Terraform run everything, or let your own pipeline
run Terraform and keep only the state there.

## Use another backend

The tools don't mind which backend you use, because they only run `terraform init`. We've run them with R2 only, so try yours in
a test project first. Change `backend.tf` in each stack, and put the shared settings in `backend.hcl`:

```hcl
# backend.tf
terraform {
  backend "azurerm" {
    key = "accounts/main/website/terraform.tfstate"
  }
}
```

```hcl
# backend.hcl
resource_group_name  = "terraform"
storage_account_name = "exampleterraform"
container_name       = "cloudflare"
use_azuread_auth     = true
```

Then delete the `state` folder, `tools/first_run.py` and `tools/state_backup.py`, and take the two `state_backup.py` steps
out of the pipeline. They're only for R2. Turn on versioning or soft delete for the bucket you use.

## Move from one to another

1. Stop the pipeline, so nobody applies.
2. Change `backend.tf` and `backend.hcl`.
3. For each stack, run `terraform init -migrate-state -backend-config=<path to backend.hcl>`. For HCP Terraform, leave out
   `-backend-config`, and the `-migrate-state` as well.
4. Run `python3 tools/stack.py plan <stack>` and check that nothing would change.
5. Start the pipeline again. Delete the old state once you're sure.

Next: [bring in what already exists](03-existing.md).
