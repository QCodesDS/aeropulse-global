"""Static Security & FinOps Policy Tests for AWS Terraform IaC (`infra/terraform/`)."""

from __future__ import annotations

from pathlib import Path

TF_DIR = Path("infra/terraform")


def _read_all_tf() -> str:
    files = sorted(TF_DIR.glob("*.tf"))
    assert len(files) >= 8, "Expected modular Terraform files in infra/terraform/"
    return "\n".join(f.read_text(encoding="utf-8") for f in files)


def test_terraform_enforces_s3_security_and_lifecycle_finops() -> None:
    content = _read_all_tf()
    assert 'resource "aws_s3_bucket_public_access_block" "lakehouse"' in content
    assert 'resource "aws_s3_bucket_public_access_block" "serving"' in content
    assert "block_public_acls       = true" in content
    assert "restrict_public_buckets = true" in content
    assert 'resource "aws_s3_bucket_lifecycle_configuration" "lakehouse_finops"' in content
    assert "expire-raw-bronze-after-retention" in content


def test_terraform_enforces_athena_scan_cutoff_and_budgets_guardrail() -> None:
    content = _read_all_tf()
    assert "bytes_scanned_cutoff_per_query" in content
    assert 'resource "aws_budgets_budget" "monthly_guardrail"' in content
    assert "threshold                  = 40" in content
    assert "threshold                  = 100" in content


def test_terraform_uses_cloudfront_oac_and_least_privilege_iam() -> None:
    content = _read_all_tf()
    assert 'resource "aws_cloudfront_origin_access_control" "serving_oac"' in content
    assert "AWS:SourceArn" in content
    assert "AdministratorAccess" not in content
    assert '"s3:*"' not in content
    assert "AKIA" not in content  # Guard against accidental hardcoded AWS access keys
