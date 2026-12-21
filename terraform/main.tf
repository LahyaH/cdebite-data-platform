# Create a unique S3 bucket for raw data
resource "aws_s3_bucket" "raw_data" {
  bucket_prefix = "cdebite-raw-"

  tags = {
    Project     = var.project_name
    Environment = var.environment
    Purpose     = "Raw data storage"
  }
}

# Block public access
resource "aws_s3_bucket_public_access_block" "raw_data" {
  bucket = aws_s3_bucket.raw_data.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Enable encryption
resource "aws_s3_bucket_server_side_encryption_configuration" "raw_data" {
  bucket = aws_s3_bucket.raw_data.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}