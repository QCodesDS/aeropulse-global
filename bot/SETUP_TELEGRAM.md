# Setup Guide: Activate Your Free Telegram Alert Bot (2 Minutes, 0 USD)

## Step 1: Create Your Bot on Telegram
1. Open Telegram and search for **`@BotFather`** (verified blue tick).
2. Send `/newbot`.
3. Choose a display name, e.g. `AeroPulse Air Quality Bot`.
4. Choose a username ending in `bot`, e.g. `aeropulse_air_bot`.
5. Copy the **HTTP API Token** (`123456789:AAH...`).

## Step 2: Test Locally on Your Machine (0 USD)
1. Paste the token into `.env`:
   ```env
   TELEGRAM_BOT_TOKEN=123456789:AAH...
   ```
2. Build fresh Gold data (if not yet built):
   ```powershell
   uv run aeropulse-build
   ```
3. Start the interactive bot:
   ```powershell
   uv run aeropulse-bot
   ```
4. Open your bot in Telegram and send `/start` → choose `Tiếng Việt` or `English` → tap a district (e.g. `Hanoi · Cau Giay`) → try `/now` and `/threshold 35`!

## Step 3: Run 24/7 Live for Real Users (0 USD Forever)
1. Create a free **Neon PostgreSQL** database at https://neon.tech (0.5 GB Always Free, no credit card).
2. Add two GitHub Repository Secrets (`Settings -> Secrets and variables -> Actions`):
   - `TELEGRAM_BOT_TOKEN`: your BotFather token
   - `DATABASE_URL`: your Neon Postgres connection string (`postgresql://...`)
3. Every 2 hours, `.github/workflows/deploy-dashboard.yml` automatically refreshes Apache Iceberg → `dbt Core` → GitHub Pages AND dispatches idempotent **Morning Clean-Running Digests** & **PM2.5 Spike Alerts** to all real subscribers!
4. For instant `/start` & `/now` replies 24/7, deploy `bot/lambda_handler.py` to **AWS Lambda (Always Free 1M req/month)** and register its Function URL via:
   ```powershell
   uv run aeropulse-bot --set-webhook https://<your-lambda-url>/
   ```
