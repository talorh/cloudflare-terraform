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
already have, and the pipeline, one step at a time. Try it in an account that isn't production first.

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

## Work on this repository

Read [CONTRIBUTING.md](CONTRIBUTING.md). To report a security problem, read [SECURITY.md](SECURITY.md).

AI agents helped to build it. [STANDARDS.md](STANDARDS.md) has the rules we keep, and the skills those agents worked from.

## Licence

[MIT](LICENSE). This project is unofficial, and is provided as is. "Cloudflare" is a trademark of Cloudflare, Inc., and
"Terraform" is a trademark of HashiCorp, Inc. Neither company endorses this project.
