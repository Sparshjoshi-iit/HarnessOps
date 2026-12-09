# Terraform (plan-only)

This directory is **plan-only scaffolding**. HarnessOps does not apply it and creates no cloud
resources. `terraform plan` was **not run** here because Terraform is not installed in this
environment; no credentials are configured. The resource block in `main.tf` is commented out on
purpose. If you later want a plan, install Terraform, configure a provider, and run `terraform plan`
— still without applying, until you explicitly approve spend.
