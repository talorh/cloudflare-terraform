# Account, members and tokens

Sets the rules for the whole Cloudflare account: two-factor authentication, who can sign in and with which roles, alerts, and API tokens for your automation.

**Plan:** All plans. Dashboard sign-in through your identity provider ([SSO](https://developers.cloudflare.com/fundamentals/account/account-security/dashboard-sso/)) has its own requirements.

## Before you apply

- Import the account first. It already exists, and Terraform can't make it again.
- Make sure every member has two-factor authentication on. This folder requires it, and anyone without it can't use the account until they set it up.

Then follow [how to run an example](../README.md#run-one).

## Good to know

- Terraform stores the value of every token it creates in state. In production, create tokens in the dashboard and keep them in your vault.
- `cloudflare_sso_connector` starts turned off. Verify your domain and test a sign-in before you set `enabled = true`, and keep one Super Administrator who can still sign in another way.
- Copy role names from **Manage Account > Members > Roles**. A wrong name stops the plan and says so.

## Resources and permissions

<!-- table: start -->
| Resource | Token permission | Import ID |
|---|---|---|
| `cloudflare_account` | Account Settings Write | `<account_id>` |
| `cloudflare_account_member` | Account Settings Write | `<account_id>/<member_id>` |
| `cloudflare_account_token` | Account API Tokens Write | `<account_id>/<token_id>` |
| `cloudflare_api_token` | API Tokens Write | `<token_id>` |
| `cloudflare_notification_policy` | Notifications Write | `<account_id>/<policy_id>` |
| `cloudflare_notification_policy_webhooks` | Notifications Write | `<account_id>/<webhook_id>` |
| `cloudflare_oauth_client` | OAuth Client Write | Can't be imported |
| `cloudflare_security_insights_configuration` | Not documented | `<account_id>` |
| `cloudflare_sso_connector` | SSO Connector Write | `<account_id>/<sso_connector_id>` |
| `cloudflare_user_group` | Account Settings Write | `<account_id>/<user_group_id>` |
| `cloudflare_user_group_members` | Account Settings Write | `<account_id>/<user_group_id>` |
<!-- table: end -->
