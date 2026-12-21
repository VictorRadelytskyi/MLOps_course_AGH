output "bucket_arns" {
  description = "Bucket ARNs keyed by AWS region"
  value = {
    (var.regions[0]) = aws_s3_bucket.s3_us_east_1.arn
    (var.regions[1]) = aws_s3_bucket.s3_us_west_2.arn
  }
}

output "bucket_regions" {
  description = "AWS region keyed by bucket name"
  value = {
    (aws_s3_bucket.s3_us_east_1.id) = var.regions[0]
    (aws_s3_bucket.s3_us_west_2.id) = var.regions[1]
  }
}

output "replication_status" {
  description = "Replication role of each bucket in the configured replication direction"
  value = var.replication_enabled ? {
    (var.regions[0]) = "source: replication enabled"
    (var.regions[1]) = "destination: receives replicas"
    } : {
    (var.regions[0]) = "disabled"
    (var.regions[1]) = "disabled"
  }
}