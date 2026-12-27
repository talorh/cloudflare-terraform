# Set up the provider

The provider is the part of Terraform that talks to Cloudflare. It needs two things: a version, and an API token.

## 1. Install Terraform

Use version 1.11 or later. Check it with `terraform version`.

Everyone should run the same version. This downloads the one that the pipelines use, and checks its hash:

```bash
python3 tools/install_tools.py .bin
export PATH="$PWD/.bin:$PATH"
```

## 2. Create an API token

Cloudflare has three kinds of credentials:

| Kind | Use it for |
|---|---|
| **Account API token** | Everything here. It belongs to the account, so it keeps working when someone leaves |
| User API token | Page Rules, and the few things that [don't accept account tokens](https://developers.cloudflare.com/fundamentals/api/get-started/account-owned-tokens/) |
| Global API key | Only [organizations and shared rules](../examples/organization/README.md). It can do everything its owner can, so never give it to a pipeline |

To make an account API token:

1. Open [Account API tokens](https://dash.cloudflare.com/?to=/:account/api-tokens) and choose **Create Token**.
2. Add only the permissions you need. Each [example](../examples/README.md) lists its own.
3. Choose only the zones it should reach, unless Terraform will also create zones.
4. Under **Client IP address filtering**, allow only the addresses your pipeline runs from, if they're fixed.
5. Set an end date.
6. Create it, and copy the value to your password vault. Cloudflare shows it once.

Make two for each account: one that can only read, for plans, and one that can write, for applies.
[Set up the pipeline](05-pipelines.md) explains why.

## 3. Give the token to Terraform

Put it in an environment variable. Don't write it in a file, because files get committed.

```bash
read -rs CLOUDFLARE_API_TOKEN      # paste the token and press Enter
export CLOUDFLARE_API_TOKEN
```

In Windows PowerShell, use `$env:CLOUDFLARE_API_TOKEN = Read-Host -MaskInput`. It needs PowerShell 7.1 or later.

Check that it works:

```bash
curl -s "https://api.cloudflare.com/client/v4/accounts/<account_id>/tokens/verify" \
  -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN"
```

You should see `"status":"active"`. For a user API token, use `/client/v4/user/tokens/verify` instead.

## 4. Add the provider

The templates and examples already have these two files. This is all they need:

```hcl
# terraform.tf
terraform {
  required_version = ">= 1.11, < 2.0"

  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 5.30"
    }
  }
}
```

```hcl
# providers.tf
provider "cloudflare" {}
```

The provider block is empty because it reads the token from the environment.

## 5. Lock the version

`terraform init` writes `.terraform.lock.hcl`, which records the exact provider version and its hashes. Commit it. After
that, Terraform refuses a provider file that doesn't match.

The lock files here cover Linux, macOS and Windows. [Upgrade the provider](06-operations.md#upgrade-terraform-or-the-provider)
shows how to update them.

## Behind a company proxy, or with no internet

| Need | Do this |
|---|---|
| Go through a proxy | Set `HTTPS_PROXY`. Terraform and the tools here both use it |
| Trust your company's own certificate | Add it to the certificate store of the machine that runs Terraform |
| Download Terraform and TFLint from your own mirror | Set `TERRAFORM_MIRROR` and `TFLINT_MIRROR` to the folders that hold the zip files. The hashes still have to match |
| Download the provider from your own mirror | Fill a folder with `terraform providers mirror`, then point to it with [`provider_installation`](https://developer.hashicorp.com/terraform/cli/config/config-file#provider-installation) in your Terraform CLI config |

Terraform must be able to reach `api.cloudflare.com`. For state in R2, it also needs
`<account_id>.r2.cloudflarestorage.com`.

Next: [choose a home for state](02-state.md).
