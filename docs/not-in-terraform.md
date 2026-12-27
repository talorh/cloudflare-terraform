# What Terraform can't manage

These parts of Cloudflare have settings, but version 5.30 of the provider has no resource for them. We compared the provider with
the Cloudflare API on 27 December 2026.

Set these up in the dashboard, with the [`cf` command](https://developers.cloudflare.com/cf/) or through the API. Write down what
you chose, so that you can rebuild it.

| Area | What's missing | Use instead |
|---|---|---|
| [Agent Memory](https://developers.cloudflare.com/agent-memory/) | Namespaces | `cf agent-memory` |
| [Artifacts](https://developers.cloudflare.com/artifacts/) | Namespaces and repositories | `cf artifacts` |
| [Containers](https://developers.cloudflare.com/containers/) | Applications | `cf deploy`, with your code |
| [Custom nameservers](https://developers.cloudflare.com/dns/nameservers/custom-nameservers/) | Account-level name servers | `cf custom-nameservers` |
| [DMARC management](https://developers.cloudflare.com/dmarc-management/) | Reports | Dashboard. Manage the DNS records themselves in Terraform |
| Fraud detection | Settings | `cf fraud` |
| [K2](https://developers.cloudflare.com/k2/) | Streams | `cf k2` |
| [Network Interconnect](https://developers.cloudflare.com/network-interconnect/) | Interconnects | `cf network-interconnects`, with your account team |
| [Queues event subscriptions](https://developers.cloudflare.com/queues/event-subscriptions/) | Subscriptions | `cf queues` |
| [Registrar](https://developers.cloudflare.com/registrar/) | Domain registrations and contacts | `cf registrar` |
| Resource tags | Tags on zones and account resources | `cf tags` |
| [Smart Shield](https://developers.cloudflare.com/smart-shield/) | Its combined settings | `cf smart-shield`. Health checks and Argo have resources of their own |
| [Vectorize](https://developers.cloudflare.com/vectorize/) | Indexes | `cf vectorize` |
| [Version management](https://developers.cloudflare.com/version-management/) | Zone environments | Dashboard |
| [Workers Builds](https://developers.cloudflare.com/workers/ci-cd/builds/) | Links from a repository to a Worker | Dashboard, or the API |
| Workers observability | Export destinations | Dashboard, or the API |
| [Zaraz](https://developers.cloudflare.com/zaraz/) | The whole configuration | `cf zaraz` |

New resources arrive often. Before you work around a gap, check
[the provider's documentation](https://registry.terraform.io/providers/cloudflare/cloudflare/latest/docs).

## Things to leave out of Terraform

Some things have a resource but don't belong in it:

- **Data.** Files in R2, rows in D1 and values in KV change all the time. Terraform is for the bucket, not what's in it.
- **Worker code that developers release often.** Let their own pipeline deploy it, and keep the routes and storage here.
- **One-off jobs**, such as purging the cache or a packet capture. Use `cf` or the API.
- **Billing**, unless your account team agrees.
