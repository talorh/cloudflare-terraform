# State goes to the bucket named in backend.hcl. The key must be different for every stack.
terraform {
  backend "s3" {
    key = "accounts/non-production/zones/example.net/terraform.tfstate"
  }
}
