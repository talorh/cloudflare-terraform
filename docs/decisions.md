# Decisions

Why this project is built the way it is. Each one was made in December 2026. If one changes, add a new entry that replaces it.

## 1. Keep state in R2 unless you choose HCP Terraform

Terraform needs somewhere safe for its state. R2 is in the account you already have, costs very little and needs no other
contract. HCP Terraform has approvals and old versions built in, but it's one more supplier to assess.

**What it costs us:** R2 keeps no old versions of a file, so we make our own backups in a locked bucket. The lock
stops R2 keys, and not someone who can edit the bucket.
**What would change it:** object versioning in R2.

## 2. One small state for each part of each account

A mistake can only reach what's in one state, and each team can own its part. One state for everything would be simpler to
set up, but slow to plan and risky to change.

**What it costs us:** more folders, and a value such as a zone ID has to be copied between them.

## 3. Write the code out in full

The examples use plain resources, and there are only three small modules. A reviewer can read a file and know what it does.
A large module that wraps everything would save typing, and hide what's going on.

**What it costs us:** some repetition, mostly in `terraform.tf` and `variables.tf`.

## 4. Approve a fingerprint, and not a stored plan

The usual advice is to save the plan, approve it and apply that file. But a plan file holds secrets, so CI would have to store
them. We store a hash of what the plan does. The apply job plans again, and stops if the hash is different.

**What it costs us:** one more plan on each apply. **What it gives us:** nothing to steal, and the same steps in every CI
system.

## 5. Ask for a reason before anything is removed or weakened

Reviewers miss deletions in long plans, and Terraform shows a deleted firewall rule only as a small update. So a tool reads the
plan, and stops until someone writes down why.

**What it costs us:** one more step for a planned removal.

## 6. Our own discovery tool

Cloudflare's [cf-terraforming](https://github.com/cloudflare/cf-terraforming) writes code one resource type at a time. We wanted
one command for a whole account, a report of what couldn't be read, and proof that the import changes nothing. Terraform's own
`terraform query` would be better still, but version 5.30 of the provider doesn't support it.

**What would change it:** list resources in the Cloudflare provider.

## 7. Tools in plain Python, with no packages

Python is on most build machines, and works the same on Windows. With no packages, there's nothing to approve or patch.

**What it costs us:** a little more code, such as signing requests to R2 ourselves.

## 8. Terraform only

Everything is tested with HashiCorp Terraform. Other tools that read the same language may work, but we don't test them.

## 9. Prefer post-quantum key exchange, and require it only by choice

Traffic that someone records today can be decrypted once a large quantum computer exists. So every setting that turns
post-quantum key exchange on is on, and a plan that turns one off needs a reason. The one exception is the link from
Cloudflare to your web server. There the baseline uses it when the server can, and doesn't insist.

**What it costs us:** a web server that can't do it keeps talking to Cloudflare the classical way, and nothing tells you. On
an Enterprise zone that lasts until Cloudflare has tested the server, which can take several weeks.
**What would change it:** most web servers supporting it. Requiring it today gives visitors error 525 on any that don't,
and Cloudflare's own advice is to test first. `post_quantum_origin = "require"` is one line when you're ready.
