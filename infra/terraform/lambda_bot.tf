# ---------------------------------------------------------------------------
# Optional AWS Lambda Graviton2 (ARM64) Telegram Webhook (Always Free: 1M req/mo)
# Enable via `-var="enable_lambda_webhook=true"` once deployment zip is built.
# ---------------------------------------------------------------------------

data "archive_file" "bot_placeholder_zip" {
  count       = var.enable_lambda_webhook ? 1 : 0
  type        = "zip"
  source_dir  = "${path.module}/../../bot"
  output_path = "${path.module}/.build/aeropulse_bot.zip"
}

resource "aws_iam_role" "lambda_bot" {
  count = var.enable_lambda_webhook ? 1 : 0
  name  = "${var.project_name}-telegram-lambda-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "lambda_basic_logs" {
  count      = var.enable_lambda_webhook ? 1 : 0
  role       = aws_iam_role.lambda_bot[0].name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

resource "aws_cloudwatch_log_group" "lambda_bot" {
  count             = var.enable_lambda_webhook ? 1 : 0
  name              = "/aws/lambda/${var.project_name}-telegram-bot-${var.environment}"
  retention_in_days = 14
}

resource "aws_lambda_function" "telegram_bot" {
  count            = var.enable_lambda_webhook ? 1 : 0
  function_name    = "${var.project_name}-telegram-bot-${var.environment}"
  role             = aws_iam_role.lambda_bot[0].arn
  handler          = "lambda_handler.lambda_handler"
  runtime          = "python3.11"
  architectures    = ["arm64"]
  memory_size      = 256
  timeout          = 15
  filename         = data.archive_file.bot_placeholder_zip[0].output_path
  source_code_hash = data.archive_file.bot_placeholder_zip[0].output_base64sha256

  environment {
    variables = {
      TELEGRAM_BOT_TOKEN      = var.telegram_bot_token
      TELEGRAM_WEBHOOK_SECRET = var.telegram_webhook_secret
      DATABASE_URL            = var.database_url
      DASHBOARD_URL           = "https://${aws_cloudfront_distribution.serving_cdn.domain_name}/"
    }
  }

  depends_on = [aws_cloudwatch_log_group.lambda_bot]
}

resource "aws_lambda_function_url" "telegram_bot" {
  count              = var.enable_lambda_webhook ? 1 : 0
  function_name      = aws_lambda_function.telegram_bot[0].function_name
  authorization_type = "NONE"
}
