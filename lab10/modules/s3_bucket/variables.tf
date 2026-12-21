variable "bucket_name_prefix" {
  description = "Prefix used to construct the S3 bucket name"
  type        = string
  default     = "mlops-course"
}

variable "region" {
  description = "AWS region where the S3 bucket is created"
  type        = string
  default     = "us-east-1"
}

variable "random_suffix" {
  description = "Random suffix used to make the bucket name unique"
  type        = string
}

variable "lifecycle_days" {
  description = "Number of days before objects transition to the configured storage class"
  type        = number
  default     = 90
}

variable "lifecycle_storage_class" {
  description = "S3 storage class for transitioned objects"
  type        = string
  default     = "GLACIER"
}