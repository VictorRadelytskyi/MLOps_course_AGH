variable "github_token" {
  description = "GitHub Personal Access Token"
  type        = string
  sensitive   = true
}

variable "repository_name" {
  description = "Name of the GitHub repo to create"
  type        = string
  default     = "terraform-managed-repo"
}

variable "repository_description" {
  type    = string
  default = "Repo managed by Terraform"
}

variable "visibility" {
  description = "Whether the GitHub repository should be public"
  type        = bool
  default     = false
}

variable "regions" {
  description = "AWS regions for the S3 buckets"
  type        = list(string)
  default     = ["us-east-1", "us-west-2"]
}

variable "bucket_name_prefix" {
  description = "Prefix used to construct globally unique S3 bucket names"
  type        = string
  default     = "multi-region-bucket"
}