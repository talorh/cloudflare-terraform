# Manage Cloudflare with Terraform

A starting point for running Cloudflare as code. It gives you:

- **A project of your own**, made with one command, with the pipeline for your CI system.
- **What you already have, as code.** A tool reads your account and writes the Terraform, without changing anything.
- **An example for nearly everything** the Cloudflare Terraform provider can manage.
- **Changes that a person approves**, with a reason on record before anything is removed or weakened.

It suits one person with one website, and a company with many accounts and teams. Both start the same way.

> **This isn't a Cloudflare product, and Cloudflare doesn't support it.** Please don't open Cloudflare support tickets
> about it. For the provider itself, see [Cloudflare's Terraform documentation](https://developers.cloudflare.com/terraform/).

## Start a project

You need [Terraform](https://developer.hashicorp.com/terraform/install) 1.11 or later, Python 3.9 or later, and Git.
There are no Python packages to install.

**1. Get this repository.** Clone it, or download it as a ZIP file:

```bash
git clone https://github.com/talorh/cloudflare-terraform.git
cd cloudflare-terraform
```

**2. Make your project.** This creates a new folder with only the parts you chose:

```bash
python3 new-project.py ../my-cloudflare --template single-account --ci github --state r2
```

| Option | Choose |
|---|---|
| `--template` | `single-account` for one account and a website. `multi-account` for separate production and non-production accounts, with members, Zero Trust and audit logs |
| `--ci` | Where your changes get approved: `github`, `gitlab`, `azure`, `jenkins` or `none` |
| `--state` | `r2` keeps Terraform's state in your own Cloudflare account. `hcp` uses HCP Terraform, once called Terraform Cloud |

**3. Follow the README in your new project.** It takes you through the API token, the state bucket, taking over what you
already have, and the pipeline, one step at a time.

To look before you connect an account, run `python3 tools/stack.py check` in the new folder. It tests everything there
without a token.

On Windows, type `py` wherever you see `python3`.

## Find what you need

| I want to | Read |
|---|---|
| Set up the provider and an API token | [Set up the provider](docs/01-provider.md) |
| Keep state in R2, HCP Terraform or somewhere else | [Choose a home for state](docs/02-state.md) |
| Bring what I already have into Terraform | [Bring in what already exists](docs/03-existing.md) |
| Run many accounts, domains and teams | [Organise accounts and teams](docs/04-accounts.md) |
| Approve changes, or use the automation we already have | [Set up the pipeline](docs/05-pipelines.md) |
| Handle drift, a bad change, a lost state or an upgrade | [Run it day to day](docs/06-operations.md) |
| See an example for a product | [Examples](examples/README.md) |
| Look up one resource type | [Every resource type](docs/coverage.md) |
| Know what Terraform can't do yet | [What Terraform can't manage](docs/not-in-terraform.md) |
| Review the security of this | [Security](docs/security.md) and [controls and evidence](docs/controls.md) |
| Know which connections are post-quantum | [Post-quantum encryption](docs/post-quantum.md) |
| Fix an error | [Troubleshooting](docs/troubleshooting.md) |
| Know why it's built this way | [Decisions](docs/decisions.md) |

Using an AI coding agent? Point it at [AGENTS.md](AGENTS.md). Every new project gets one of its own as well.

## How a change reaches Cloudflare

```mermaid
flowchart LR
    edit["You edit a file"] --> pr["Pull request"]
    pr --> check["Checks and a plan<br/>read-only credentials"]
    check --> review["Someone reviews<br/>and merges"]
    review --> plan["A fresh plan"]
    plan --> approve["An approver says yes"]
    approve --> apply["The same plan is applied<br/>write credentials"]
    apply --> record["Record kept,<br/>state backed up"]
```

- **Small blast radius.** Each part of each account has its own state, so a mistake in one can't touch the rest.
- **No surprises.** If anything changed after the approval, the apply stops.
- **Dangerous changes need a reason.** A plan that deletes something, takes out a firewall rule or weakens security stops
  until someone writes down why.
- **Changes made by hand get noticed.** A check compares Cloudflare with the code every weekday.

## What has been tested

Tested in December 2026, with Terraform 1.17 and version 5.30 of the Cloudflare provider.

| Part | How it was tested |
|---|---|
| Examples | All are validated and planned against a mock provider. We also created 131 of the 278 resource types in a real account and on a live domain, checked that a second plan showed no changes, and deleted them. [The list](docs/coverage.md) shows which. On the domain, the rules only matched one made-up hostname, and Gateway rules were made turned off. Managed WAF rules and DNSSEC haven't been applied |
| Templates | Setting up state is tested for real. The `zero-trust` stack was applied in a real account, with its rule turned off. The `account` stack was planned against a real account, where it took over the account and found the roles. It wasn't applied, because it makes two-factor authentication compulsory. The `website` stack has only been planned, because it needs a domain that's new |
| Discovery | Run against a real account and a live domain on 27 December 2026. It wrote the code for 72 objects. We made two stacks of it with `stack.py new`, and imported 69. A second plan showed no changes, and no write reached Cloudflare. We left out 3: an identity provider and a service token that the import would have updated, and a secrets store, which provider 5.30 can't import. A day later we checked the 21 lists in that account that say how long they are, and it read all of each one |
| State in R2 | Run in a real account with real, limited keys: first setup, plan with read-only credentials, approval, apply, two runs at once, drift, backup, a try at changing a locked backup, and restore. Terraform uploads a state above 5 MB in parts, and backing one up has only been tested against a stand-in |
| Post-quantum key exchange | [Measured on 27 December 2026](docs/post-quantum.md#what-we-tested-and-what-we-didnt). Terraform, the provider and R2 negotiate it, and HCP Terraform's servers don't. Requiring it from a web server wasn't applied for real |
| Other backends, such as S3 or Azure | Not tested |
| HCP Terraform setup | Validated, and planned against a mock provider. Not run in a real organisation |
| Jenkins pipeline | Run on a real Jenkins server, against stand-ins for Cloudflare and R2: plan, approval, a refused approval, apply, a refused deletion and drift |
| GitHub Actions and GitLab pipelines | Plan and apply run on one machine with `act` and `gitlab-ci-local`, and checked against each vendor's schema. Not run on their servers, so test your approval settings there |
| Azure pipeline | Checked against Azure's schema. Not run |
| Tools | Tested on Linux with Python 3.9, 3.13 and 3.14, and on Windows with Python 3.13. They passed on macOS once, and CI doesn't test it. The end-to-end tests, which run Terraform, have only run on Linux. Stopping an apply with Ctrl-C hasn't been tested on Windows |

Try it in an account that isn't production before you trust it with one that is.

## Work on this repository

Read [CONTRIBUTING.md](CONTRIBUTING.md). To report a security problem, read [SECURITY.md](SECURITY.md).

AI agents helped to build it. [STANDARDS.md](STANDARDS.md) has the rules we keep, and the skills those agents worked from.

## Licence

[MIT](LICENSE). This project is unofficial, and is provided as is. "Cloudflare" is a trademark of Cloudflare, Inc., and
"Terraform" is a trademark of HashiCorp, Inc. Neither company endorses this project.
