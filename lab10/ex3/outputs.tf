output "bucket_arns" {
  description = "Bucket ARNs keyed by AWS region"
  value = {
    (var.regions[0]) = module.s3_us_east_1.bucket_arn
    (var.regions[1]) = module.s3_us_west_2.bucket_arn
  }
}

output "bucket_regions" {
  description = "AWS region keyed by bucket name"
  value = {
    (module.s3_us_east_1.bucket_id) = module.s3_us_east_1.bucket_region
    (module.s3_us_west_2.bucket_id) = module.s3_us_west_2.bucket_region
  }
}