# Examples

Each folder shows one product with settings that are safe to start from. [Add one to your project](#use-one-in-your-project),
or [run a folder by itself](#run-one) to learn how it works.

New to this? Start with [zone](zone/README.md), then [dns](dns/README.md), then [waf](waf/README.md).

## Find an example

**Websites and domains**

| Example | What it does |
|---|---|
| [zone](zone/README.md) | Adds a domain with secure settings |
| [dns](dns/README.md) | DNS records and DNSSEC |
| [dns-advanced](dns-advanced/README.md) | Zone transfers and DNS Firewall |
| [tls](tls/README.md) | Certificates and TLS versions |
| [mtls](mtls/README.md) | Client certificates and origin pulls |
| [rules](rules/README.md) | Redirects, headers and error pages |
| [cache-and-performance](cache-and-performance/README.md) | Caching, Argo and speed tests |
| [load-balancing](load-balancing/README.md) | Failover between data centres |
| [waiting-room](waiting-room/README.md) | A queue for busy pages |
| [saas-hostnames](saas-hostnames/README.md) | Your customers' own domains |
| [spectrum](spectrum/README.md) | Protection for services that aren't websites |

**Application security**

| Example | What it does |
|---|---|
| [waf](waf/README.md) | WAF rules for one zone |
| [waf-account](waf-account/README.md) | The same WAF rules for many zones |
| [bots-and-turnstile](bots-and-turnstile/README.md) | Bot protection and form checks |
| [api-security](api-security/README.md) | API schemas, tokens and scans |
| [ai](ai/README.md) | AI Gateway, AI Search and prompt checks |
| [threat-intelligence](threat-intelligence/README.md) | Requests to Cloudforce One |

**Zero Trust and networks**

| Example | What it does |
|---|---|
| [zero-trust-access](zero-trust-access/README.md) | Sign-in for private apps, servers and AI tools |
| [zero-trust-gateway](zero-trust-gateway/README.md) | DNS, web and network filtering |
| [zero-trust-networks](zero-trust-networks/README.md) | Tunnels and private routes |
| [zero-trust-devices](zero-trust-devices/README.md) | Device settings and health checks |
| [zero-trust-dlp](zero-trust-dlp/README.md) | Data loss prevention |
| [zero-trust-casb-and-risk](zero-trust-casb-and-risk/README.md) | SaaS scans and risk scores |
| [zero-trust-multi-account](zero-trust-multi-account/README.md) | Trust between accounts |
| [email-security](email-security/README.md) | Phishing protection |
| [cloud-workload-security](cloud-workload-security/README.md) | Checks on cloud API calls |
| [network-services](network-services/README.md) | Cloudflare WAN, Magic Transit and packet filtering |
| [ip-addressing](ip-addressing/README.md) | Your own IP addresses, and data location |

**Developer platform**

| Example | What it does |
|---|---|
| [workers](workers/README.md) | Workers with databases, queues and secrets |
| [workers-releases](workers-releases/README.md) | Step-by-step releases and feature flags |
| [pages](pages/README.md) | Websites on Pages |
| [r2-storage](r2-storage/README.md) | Buckets, retention and pipelines |
| [media](media/README.md) | Images, video and calls |
| [email](email/README.md) | Email Routing and Email Sending |

**Account**

| Example | What it does |
|---|---|
| [account](account/README.md) | Members, tokens and alerts |
| [organization](organization/README.md) | Many accounts, with shared rules |
| [logs](logs/README.md) | Logs to your storage or SIEM |
| [billing](billing/README.md) | Plans and add-ons |

[Every resource type](../docs/coverage.md) lists where each one is used, and why a few have no example.

## Use one in your project

In a [project of your own](../README.md#start-a-project), one command makes a stack of an example, with its own state:

```bash
python3 tools/stack.py new accounts/<account>/waf --from <path to this repository>/examples/waf
```

Then read the README it brought with it, put your own values in `terraform.tfvars`, and delete the files you don't need.
Plan it with `python3 tools/stack.py plan accounts/<account>/waf`.

## Run one

You need Terraform 1.11 or later, and an API token with the permissions in the example's table.

```bash
cd examples/zone
cp terraform.tfvars.example terraform.tfvars   # then put in your own values
export CLOUDFLARE_API_TOKEN=...
terraform init
terraform plan
```

Read the plan. If it's what you want, run `terraform apply`. State stays on your machine, which is fine for learning.
For real work, [keep it in R2](../docs/02-state.md).

**Plan** in each README says what you need to have bought. We checked these against Cloudflare's documentation on
27 December 2026. Plans change, so confirm with your account team.

[Every resource type](../docs/coverage.md) shows which ones we've created in a real account. The others have only been planned,
so expect to adjust them.

An example builds everything in its folder. Take out the files you don't need before you apply, because some products
cost money or need an add-on.

## Read the tables

**Token permission** is the name the API uses. In the dashboard, look for the same name and choose **Edit** where the table
says Write. To only plan, choose **Read**.

The dashboard has another name for these:

| In the tables | In the dashboard |
|---|---|
| Account Rule Lists | Account Filter Lists |
| Cache Settings | Cache Rules |
| Calls | Cloudflare Realtime |
| CASB | Cloudflare CASB |
| Cloud Email Security | Email Security |
| Config Settings | Config Rules |
| Custom Errors | Custom Error Rules |
| Dynamic URL Redirects | Single Redirect |
| Images | Cloudflare Images |
| L4 DDoS Managed Ruleset | L3/4 DDoS Managed Ruleset |
| Mass URL Redirects | Bulk URL Redirects |
| Origin | Origin Rules |
| Pipelines | Workers Pipelines |
| Turnstile Sites | Turnstile |
| Waiting Rooms | Waiting Room |
| Zone Transform Rules | Transform Rules |

Cloudflare keeps [the full list](https://developers.cloudflare.com/fundamentals/api/reference/permissions/). We compared the
names on 27 December 2026.

**Import ID** is what Terraform needs to take over something that already exists.
[discover](../discover/README.md) writes these for you. You can also do one by hand:

```hcl
import {
  to = cloudflare_zone.this
  id = "<zone_id>"
}
```

## Check one without an account

Every folder has tests that use a mock provider, so they need no token:

```bash
cd examples/zone
terraform init -backend=false
terraform test -var-file=terraform.tfvars.example
```
