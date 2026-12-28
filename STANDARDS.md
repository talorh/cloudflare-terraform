# Standards

The rules this project keeps, and how each one is checked. **Every rule here is a must**, apart from the
[exceptions](#exceptions) at the end.

Where it says `check.py`, that's `python3 tools/check.py`, which CI runs on every change.

## Terraform

| Rule | Why | Checked by |
|---|---|---|
| Each folder is one state, and covers one product or one part of an account | A mistake can only reach what's in that state | `stack.py check` refuses two stacks with one state |
| Files have the names the other examples use | You know where to look | Review |
| Every variable has a type and a description. One that could do harm has a validation | A wrong value stops before Cloudflare sees it | TFLint, and a test that breaks the validation |
| `for_each` with stable keys for named things. `count` only for one or none | Taking out one item never moves the others | Review |
| Terraform and provider versions have limits, and the lock file is in Git | Everyone gets the same provider, with a known hash | `check.py terraform` won't change a lock file |
| `prevent_destroy` on anything that holds data | Terraform refuses to delete it by accident | Review |
| Nothing with an effect on traffic starts at full strength if it can start at `log` | You see what a rule would have blocked | Review |
| A comment names anything that costs money, needs an add-on or puts a secret in state | Nobody finds out from a bill or an audit | Review |

## Cloudflare

| Rule | Why | Checked by |
|---|---|---|
| **An example is proven only when it has been applied, and a second plan shows no changes** | Mock tests pass on code that Cloudflare refuses, and on code that deletes itself at the next plan | The **Applied for real** column in [every resource type](docs/coverage.md) |
| Permission names come from Cloudflare's own list | You can't make a token from a wrong name | By hand, last on 27 December 2026 |
| One ruleset for each phase of a zone | A second one fails to apply | Review |
| What already exists is imported, never created | Creating it again fails or makes a second one | The import block in the `account` stack, and discovery for the rest |
| Queues have a dead letter queue. Buckets have their public address off | Lost messages and open buckets are hard to notice | Review, and `plan_check.py` for buckets |
| Plan and price claims link to Cloudflare's page, or have a date | They change | Review |
| Post-quantum key exchange is on wherever Cloudflare has a setting for it, and required only by choice | Traffic recorded today can be decrypted later. Requiring it can take a site down | The module's tests, and `plan_check.py` stops a plan that turns it off. [What was measured](docs/post-quantum.md) |

## Secrets and access

| Rule | Why | Checked by |
|---|---|---|
| Secrets come from the environment, and are marked `sensitive` | They stay out of Git and off the screen | Review |
| No tool prints or keeps a secret, a plan value or a state value | CI logs are read by many people | A test for `plan_check.py`, and one for `discover.py` |
| Plans use credentials that can only read | A pull request can't change anything | [Two sets of credentials](docs/05-pipelines.md#give-the-pipeline-its-credentials) |
| Every token reaches one account, does one job and has an end date | A leaked one is worth less | `plan_check.py` stops a token without an end date |
| Only invented accounts, domains and people appear here | This repository is public | `check.py private` |

## Changing production

| Rule | Why | Checked by |
|---|---|---|
| Someone approves each apply, and only what they saw gets applied | The plan can change between the two | The fingerprint in `stack.py` |
| Deleting or weakening something needs a written reason | Reviewers miss it in a long plan | `plan_check.py`, or the policy in HCP Terraform |
| State is locked during an apply, and copied before and after | R2 keeps no old versions | The end-to-end test |
| Changes made by hand get found | The code stops being true | The weekday drift check |

## Tools and pipelines

| Rule | Why | Checked by |
|---|---|---|
| Python's own library only, from version 3.9, on Linux, macOS and Windows | There's nothing to install, approve or patch | CI on Linux. Review for Windows and macOS |
| Commands run as lists, never through a shell | Nobody can slip a command into a name | Ruff |
| Every network call has a time limit, and tries again after a problem that may pass | A pipeline never hangs, and doesn't fail for one lost connection | Tests, and review for the time limit |
| Ctrl-C or a cancelled job lets Terraform save its state before it stops | If it's killed, it loses track of what it just made | Tests |
| A failure stops the run, and says what to do next | A check that's skipped looks like one that passed | Tests |
| A bug fix starts with a test that fails | The bug can't come back | Review |
| Every check has been seen to fail | A check that can't fail proves nothing | Break the code once, and watch |
| Downloads have a fixed version and a SHA-256 hash. GitHub Actions have a full commit | A changed file is refused | `install_tools.py`, and zizmor |
| Every job has the least access and a time limit | A bad step can do less | zizmor and actionlint |

## Documents

| Rule | Why | Checked by |
|---|---|---|
| Plain Australian English, in short sentences, with the answer first | Readers may be new to Terraform, or in a hurry | Review |
| Each fact lives in one place, and other pages link to it | Two copies end up disagreeing | Review. `check.py links tables` finds broken links and old tables |
| Someone has run the commands in a document, or the page says that nobody has | A guide that fails at step 3 loses the reader | Review |
| Say what wasn't tested | Someone will rely on it | Review. [Every resource type](docs/coverage.md) shows which examples were applied for real |

## Exceptions

| We don't | Because |
|---|---|
| Apply a saved plan file | It holds secrets, and CI would have to store it. [We compare fingerprints](docs/decisions.md#4-approve-a-fingerprint-and-not-a-stored-plan) |
| Keep every secret out of state | A few resources create a token or a key, and Terraform saves it. Each README says which |
| Run a general security scanner in CI | Trivy has no rules for Cloudflare. We ran it by hand on 27 December 2026, and it found nothing |
| Claim that every example works | Many products need a contract, so nobody here could apply them |

## Skills behind this project

AI agents helped to build this, working from the skills below. We don't ship them, because an agent needs one clear source. What
was useful is now in the project itself.

| Skill | What it gave us | Where that lives now |
|---|---|---|
| `terraform-cloudflare-guide` | How version 5 of the provider differs, and state in R2 | [AGENTS.md](AGENTS.md) and [state](docs/02-state.md) |
| `terraform-search-import` | How to import in bulk | [discover](discover/README.md) |
| `multi-account-management` | How to split accounts, zones and teams | [Accounts and teams](docs/04-accounts.md) |
| `cf-cli` | Reading and testing against a real account | [What Terraform can't manage](docs/not-in-terraform.md) |
