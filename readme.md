# NYU Events Scraper + Digest

This script scrapes events from NYU Tandon's events page and emails a daily digest.

## Setup

1. Create a SendGrid account and generate an API key.
2. Set the following environment variables (Railway → Variables):
   - `SENDGRID_API_KEY` = your SendGrid API key
   - `FROM_EMAIL` = your verified sender email in SendGrid
   - `TO_EMAIL` = recipient email

3. Deploy on Railway and add a cron job:
   - Command: `python main.py`
   - Schedule: `0 9 * * *` (runs daily at 9 AM)

## Local Test

```bash
pip install -r requirements.txt
python main.py
