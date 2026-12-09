# Plan-only infrastructure for the HarnessOps control plane.
# This project never applies it and never creates cloud resources.
terraform {
  required_version = ">= 1.5"
}

variable "region" {
  type        = string
  default     = "us-east-1"
  description = "Region for the (never-applied) free-tier control-plane VM."
}

variable "instance_type" {
  type        = string
  default     = "t4g.small"
  description = "2 vCPU arm64 free-tier candidate; confirm the current allowance first."
}

# Example only (commented; do not apply):
# resource "aws_instance" "control_plane" {
#   ami           = "ami-example"
#   instance_type = var.instance_type
#   tags = { Name = "harnessops-control-plane" }
# }
