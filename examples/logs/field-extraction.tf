# Pulls the prompt out of calls to an AI app, so logs and rules can use it.
resource "cloudflare_field_extractor" "prompts" {
  account_id = var.account_id
  extractor  = "llm_prompts"

  rules = [{
    ref         = "chat-completions"
    description = "Prompts in chat completion requests"
    fields = [{
      name       = "prompt"
      expression = "filter(http.request.body.json.strings.values, http.request.body.json.strings.pointers[*] matches \"^/messages/\\\\d+/content$\")"
    }]
  }]
}
