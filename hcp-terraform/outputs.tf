output "workspaces" {
  description = "The workspace of each stack."
  value       = { for folder, workspace in tfe_workspace.stack : folder => workspace.name }
}
