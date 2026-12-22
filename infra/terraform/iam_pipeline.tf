# ---------------------------------------------------------------------------
# Least-Privilege IAM Role for Pipeline Runner (S3 Lakehouse + Glue + Athena)
# ---------------------------------------------------------------------------

data "aws_caller_identity" "current" {}

data "aws_iam_policy_document" "pipeline_assume_role" {
  statement {
    effect  = "Allow"
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com", "ec2.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "pipeline_runner" {
  name               = "${var.project_name}-pipeline-runner-${var.environment}"
  assume_role_policy = data.aws_iam_policy_document.pipeline_assume_role.json
}

data "aws_iam_policy_document" "pipeline_least_privilege" {
  statement {
    sid    = "LakehouseAndServingS3Scoped"
    effect = "Allow"
    actions = [
      "s3:GetObject",
      "s3:PutObject",
      "s3:DeleteObject",
      "s3:ListBucket",
      "s3:GetBucketLocation",
    ]
    resources = [
      aws_s3_bucket.lakehouse.arn,
      "${aws_s3_bucket.lakehouse.arn}/*",
      aws_s3_bucket.serving.arn,
      "${aws_s3_bucket.serving.arn}/*",
    ]
  }

  statement {
    sid    = "GlueIcebergCatalogScoped"
    effect = "Allow"
    actions = [
      "glue:GetDatabase",
      "glue:GetDatabases",
      "glue:CreateTable",
      "glue:GetTable",
      "glue:GetTables",
      "glue:UpdateTable",
      "glue:DeleteTable",
    ]
    resources = [
      "arn:aws:glue:${var.aws_region}:${data.aws_caller_identity.current.account_id}:catalog",
      "arn:aws:glue:${var.aws_region}:${data.aws_caller_identity.current.account_id}:database/${aws_glue_catalog_database.aeropulse.name}",
      "arn:aws:glue:${var.aws_region}:${data.aws_caller_identity.current.account_id}:table/${aws_glue_catalog_database.aeropulse.name}/*",
    ]
  }

  statement {
    sid    = "AthenaWorkgroupScoped"
    effect = "Allow"
    actions = [
      "athena:StartQueryExecution",
      "athena:GetQueryExecution",
      "athena:GetQueryResults",
      "athena:StopQueryExecution",
    ]
    resources = [
      aws_athena_workgroup.aeropulse.arn,
    ]
  }
}

resource "aws_iam_policy" "pipeline_least_privilege" {
  name        = "${var.project_name}-pipeline-policy-${var.environment}"
  description = "Least-privilege S3, Glue Iceberg, and Athena access for AeroPulse pipeline."
  policy      = data.aws_iam_policy_document.pipeline_least_privilege.json
}

resource "aws_iam_role_policy_attachment" "pipeline_attach" {
  role       = aws_iam_role.pipeline_runner.name
  policy_arn = aws_iam_policy.pipeline_least_privilege.arn
}
