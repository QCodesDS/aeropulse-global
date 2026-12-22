# ---------------------------------------------------------------------------
# CloudFront Origin Access Control (OAC) — Eliminates $0.09/GB Direct S3 Egress
# Always Free Tier: 1 TB data transfer out + 10M HTTP/HTTPS requests per month
# ---------------------------------------------------------------------------

data "aws_cloudfront_cache_policy" "caching_optimized" {
  name = "Managed-CachingOptimized"
}

resource "aws_cloudfront_origin_access_control" "serving_oac" {
  name                              = "${var.project_name}-serving-oac-${var.environment}"
  description                       = "OAC granting CloudFront read-only access to private serving bucket."
  origin_access_control_origin_type = "s3"
  signing_behavior                  = "always"
  signing_protocol                  = "sigv4"
}

resource "aws_cloudfront_distribution" "serving_cdn" {
  enabled             = true
  is_ipv6_enabled     = true
  default_root_object = "index.html"
  price_class         = "PriceClass_200"
  comment             = "AeroPulse Global 0-egress Gold Parquet & Dashboard CDN"

  origin {
    domain_name              = aws_s3_bucket.serving.bucket_regional_domain_name
    origin_id                = "s3-serving-origin"
    origin_access_control_id = aws_cloudfront_origin_access_control.serving_oac.id
  }

  default_cache_behavior {
    target_origin_id       = "s3-serving-origin"
    viewer_protocol_policy = "redirect-to-https"
    allowed_methods        = ["GET", "HEAD", "OPTIONS"]
    cached_methods         = ["GET", "HEAD"]
    compress               = true
    cache_policy_id        = data.aws_cloudfront_cache_policy.caching_optimized.id
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    cloudfront_default_certificate = true
  }
}

data "aws_iam_policy_document" "serving_bucket_cloudfront_only" {
  statement {
    sid       = "AllowCloudFrontServicePrincipalReadOnly"
    effect    = "Allow"
    actions   = ["s3:GetObject"]
    resources = ["${aws_s3_bucket.serving.arn}/*"]

    principals {
      type        = "Service"
      identifiers = ["cloudfront.amazonaws.com"]
    }

    condition {
      test     = "StringEquals"
      variable = "AWS:SourceArn"
      values   = [aws_cloudfront_distribution.serving_cdn.arn]
    }
  }
}

resource "aws_s3_bucket_policy" "serving_cloudfront_only" {
  bucket = aws_s3_bucket.serving.id
  policy = data.aws_iam_policy_document.serving_bucket_cloudfront_only.json
}
