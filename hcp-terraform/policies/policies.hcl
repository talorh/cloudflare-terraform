policy "cloudflare-guardrails" {
  description       = "Stops a run that removes something or weakens security."
  query             = "data.terraform.policies.cloudflare.deny"
  enforcement_level = "mandatory"
}
