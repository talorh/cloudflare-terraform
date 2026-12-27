# state-buckets

Two private R2 buckets for one account: one for Terraform state, and one for backups that nobody's key can change for 90 days.

`tools/first_run.py` applies this for you, so you rarely call it yourself.

```hcl
module "buckets" {
  source = "../../../modules/state-buckets" # from accounts/<account>/state

  account_id  = var.account_id
  bucket_name = "example-terraform-state"
}
```

| Input | Default | What it does |
|---|---|---|
| `bucket_name` | | Name of the state bucket. The backup bucket gets the same name with `-backup` added |
| `jurisdiction` | `default` | Where the data must stay: `default`, `eu`, `us` or `fedramp`. It can't be changed later |
| `backup_lock_days` | 90 | How long an R2 key can't overwrite or delete a backup |
| `backup_keep_days` | 400 | When R2 deletes a backup by itself |

The `backend_hcl` output is the `backend.hcl` file that points every stack in the account at the state bucket.

## Good to know

- The lock stops every R2 key, even one that can write. It doesn't stop a person or an API token with **Workers R2
  Storage: Edit**, because they can take the rule off. Give that to very few people, and never to a pipeline.
- Both buckets have `prevent_destroy`, so Terraform refuses to delete them.
- A plan that shortens the lock is stopped until someone writes down why.
