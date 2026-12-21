resource "aws_s3_bucket" "my_bucket" {
    bucket = "my-bucket-adsfasdf"
    tags = {
        Name = "my-bucket"
    }
}

resource "aws_s3_bucket" "my_bucket_us_west_2" {
    bucket = "my-bucket-adsfasdf-west"
    provider = aws.us_west_2
    tags = {
        Name = "my-bucket-west"
    }
}