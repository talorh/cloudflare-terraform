# Security

## Report a problem

Please don't open a public issue. On GitHub, open the **Security** tab of this repository and choose **Report a
vulnerability**. Say what could go wrong, and how to make it happen. Leave out real tokens, account IDs and domains.

One person looks after this project in their own time. You should hear back within a week.

If a Cloudflare API token has leaked, delete it in the [dashboard](https://dash.cloudflare.com/?to=/:account/api-tokens)
first, and report it afterwards.

A problem in Cloudflare itself goes to [Cloudflare's bug bounty program](https://www.cloudflare.com/disclosure/). A problem
in the provider goes to [its repository](https://github.com/cloudflare/terraform-provider-cloudflare/security).

## What's supported

Only the newest version of this repository gets fixes. A project you made from it is a copy, so compare it with the newest
version from time to time.

[Security](docs/security.md) explains how the project protects an account, and what it can't protect you from.
