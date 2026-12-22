# ---------------------------------------------------------------------------
# 1. Apache Iceberg v2 Lakehouse Bucket (Bronze / Silver / Quarantine)
# ---------------------------------------------------------------------------

resource "aws_s3_bucket" "lakehouse" {
  bucket        = "${var.project_name}-lakehouse-${var.environment}-${var.bucket_suffix}"
  force_destroy = var.environment != "prod"
}

resource "aws_s3_bucket_public_access_block" "lakehouse" {
  bucket                  = aws_s3_bucket.lakehouse.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "lakehouse" {
  bucket = aws_s3_bucket.lakehouse.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "lakehouse" {
  bucket = aws_s3_bucket.lakehouse.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "lakehouse_finops" {
  bucket = aws_s3_bucket.lakehouse.id

  rule {
    id     = "expire-raw-bronze-after-retention"
    status = "Enabled"

    filter {
      prefix = "warehouse/aeropulse/bronze_telemetry_raw/"
    }

    expiration {
      days = var.bronze_retention_days
    }

    noncurrent_version_expiration {
      noncurrent_days = 14
    }
  }

  rule {
    id     = "cleanup-athena-query-results"
    status = "Enabled"

    filter {
      prefix = "athena-results/"
    }

    expiration {
      days = 7
    }
  }

  rule {
    id     = "abort-incomplete-multipart-uploads"
    status = "Enabled"

    filter {}

    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }
}

# ---------------------------------------------------------------------------
# 2. Private Serving Bucket (Gold Parquet & Dashboard fronted by CloudFront OAC)
# ---------------------------------------------------------------------------

resource "aws_s3_bucket" "serving" {
  bucket        = "${var.project_name}-serving-${var.environment}-${var.bucket_suffix}"
  force_destroy = true
}

resource "aws_s3_bucket_public_access_block" "serving" {
  bucket                  = aws_s3_bucket.serving.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "serving" {
  bucket = aws_s3_bucket.serving.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}
