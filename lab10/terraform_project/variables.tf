variable "aws_region" {
  description = "AWS region for the ECR repository"
  type        = string
  default     = "eu-central-1"
}

variable "ecr_repository_name" {
  description = "Name of the ECR repository to create"
  type        = string
  default     = "mlops-course-ecr"
}

variable "regions" {
  description = "AWS regions for the source and replica buckets"
  type        = list(string)
  default     = ["us-east-1", "us-west-2"]

  validation {
    condition     = length(var.regions) == 2
    error_message = "Provide exactly two regions: source first, replica second."
  }
}

variable "bucket_name_prefix" {
  description = "Prefix used to construct globally unique S3 bucket names"
  type        = string
  default     = "mlops-course"
}
