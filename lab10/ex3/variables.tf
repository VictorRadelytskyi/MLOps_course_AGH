variable "regions" {
  description = "AWS regions for the S3 buckets"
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
  default     = "multi-region-bucket"
}