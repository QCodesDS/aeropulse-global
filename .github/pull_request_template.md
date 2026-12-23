## Summary
<!-- Briefly describe what this PR changes and why -->
-

## Type of Change
- [ ] `feat` — New feature / pipeline capability
- [ ] `fix` — Bug fix / data quality correction
- [ ] `docs` — Documentation, README, or ADR update
- [ ] `chore` — CI/CD, Terraform, or dependency maintenance

## Verification Checklist
- [ ] `uv run ruff check .` passes cleanly
- [ ] `uv run pytest -v` passes (including Iceberg, dbt Core & IDW tests)
- [ ] No secrets (`.env`, API tokens) or generated local data committed
- [ ] UI / mobile layout checked (if touching `dashboard/`)
