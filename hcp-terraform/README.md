# Set up HCP Terraform

This folder prepares HCP Terraform (once called Terraform Cloud) for your Cloudflare accounts. You run it once, and again
when you add an account or a stack.

It creates:

- a project for each Cloudflare account, and a workspace for each stack
- who can propose changes and who can approve them. They must be different teams
- a policy that stops a run that deletes something or weakens security, until an approver overrides it
- the Cloudflare API token for each account, where only that account's workspaces can use it

## Choose where Terraform runs

| | `runs_in = "hcp"` | `runs_in = "pipeline"` |
|---|---|---|
| Who runs Terraform | HCP Terraform | Your own pipeline |
| Who approves | A person in HCP Terraform | A person in your pipeline |
| What HCP Terraform holds | State and the Cloudflare tokens | State only |
| What checks each plan | The policy in `policies/` | `tools/plan_check.py`, with the same rules |

Teams, policies and drift checks depend on your edition. Check
[what yours includes](https://www.hashicorp.com/products/terraform/pricing) first.

State and plans travel to HCP Terraform with classical key exchange. On 27 December 2026 its servers chose `X25519` when
Terraform offered a post-quantum one as well. State in R2 travels with post-quantum key exchange.

## Set it up

**1. Sign in.** Use an account that can manage projects, workspaces and teams.

```bash
terraform login
export TF_CLOUD_ORGANIZATION=<your organisation>
export TFE_TOKEN=<a token from your user settings, with an end date>
```

**2. Make the teams.** In **Settings > Teams**, create the teams you name in `terraform.tfvars`. If your pipeline runs
Terraform, make two that only the pipeline uses, such as `pipeline-plan` and `pipeline-apply`.

**3. Start.** This creates a workspace called `cloudflare-setup` for this folder's own state:

```bash
terraform -chdir=hcp-terraform init
```

Then open that workspace, go to **Settings > General**, and set **Execution Mode** to **Local (custom)**. It needs to see
the `accounts` folder on your machine.

**4. Fill in `terraform.tfvars`.** Put in your organisation and teams. For `runs_in = "hcp"`, also put in your repository
and how HCP Terraform reaches it: the GitHub App installation ID, or the OAuth token ID from **Settings > Version
Control**.

**5. Give it the Cloudflare tokens**, only for `runs_in = "hcp"`. Terraform passes them on and doesn't keep them in state:

```bash
read -rs TOKEN                                             # paste the token and press Enter
export TF_VAR_cloudflare_api_tokens="{\"main\":\"$TOKEN\"}"  # one entry for each account
```

**6. Apply it.**

```bash
terraform -chdir=hcp-terraform apply
```

## After that

With `runs_in = "hcp"`, every pull request gets a plan. After you merge, the run waits in the workspace until someone in
the approvers team selects **Confirm & apply**.

With `runs_in = "pipeline"`, make a team token for each of the two teams. Give them to your pipeline as `TF_API_TOKEN`: the
plan team's for planning, and the apply team's for applying.

| To do this | Do this |
|---|---|
| Add a stack | Make it with `python3 tools/stack.py new`, then apply this folder again |
| Change a Cloudflare token | Set the new one as in step 5, add 1 to `token_version`, and apply |
| Remove a stack | Remove its resources first. Then take out `prevent_destroy` here, because the workspace holds the state |

HCP Terraform keeps every version of the state, so it needs no backup bucket.
