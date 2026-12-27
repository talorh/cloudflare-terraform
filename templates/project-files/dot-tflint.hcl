# The terraform plugin comes with TFLint, so nothing is downloaded.
plugin "terraform" {
  enabled = true
  preset  = "all"
}

# Files are split by subject, not only into main, variables and outputs.
rule "terraform_standard_module_structure" {
  enabled = false
}

# The lock file covers providers only, so a module version has to be exact.
rule "terraform_module_version" {
  enabled = true
  exact   = true
}
