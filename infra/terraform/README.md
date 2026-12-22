# AWS Terraform Deployment Playbook (FinOps 0–5 USD/month)

This stack provisions the full **AeroPulse Global** AWS Lakehouse & Serverless serving infrastructure with strict FinOps guardrails:
- **S3 Lakehouse Bucket** (private, SSE-S3, versioned, 90-day Bronze lifecycle expiration)
- **AWS Glue Data Catalog** (Always Free up to 1M objects/requests)
- **AWS Athena Workgroup** (hard **1 GiB per-query scan cutoff** to block runaway SQL costs)
- **AWS CloudFront OAC** (Always Free **1 TB/month egress**, eliminating S3's 0.09 USD/GB direct egress fee)
- **Least-Privilege IAM Role** (scoped only to AeroPulse S3 buckets, Glue DB, and Athena workgroup)
- **AWS Budgets Alert** (notifies at **40% actual = 2 USD** and **100% forecasted = 5 USD**)
- **Optional AWS Lambda (ARM64 Graviton2) Function URL** for 24/7 Telegram webhook (Always Free 1M req/month)

## Deploy in 5 Commands

```bash
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars (set your unique bucket_suffix and alert_email)

terraform init
terraform plan
terraform apply
```

## Switch Pipeline from Local Mode to AWS Mode

Set in `.env` (or GitHub Actions Variables/Secrets):
```env
STORAGE_MODE=aws
S3_BUCKET=<output: lakehouse_bucket_name>
S3_REGION=ap-southeast-1
```

Then run:
```bash
uv run aeropulse-build
```

## Clean Teardown (0 USD Residual Cost)

```bash
terraform destroy
```
