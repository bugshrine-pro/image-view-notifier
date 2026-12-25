# Image View Notifier

A small Python web server that displays a page and sends an email containing the UTC timestamp when a visitor chooses **Show image**. Visitors see this disclosure before loading the image. The app does not record IP addresses, browser details, or other visitor identifiers. Optional Telegram alerts also contain only the timestamp.

## Setup

1. Put a JPEG image in the repository root named `image.jpg`. Replace it with any JPG/JPEG you want to serve; keep that filename.
2. To send email alerts, configure a Gmail account and set `SMTP_USERNAME` to the sender account and `SMTP_APP_PASSWORD` to its Google App Password. The app sends timestamp-only messages to `bugshrine@gmail.com` using Gmail SMTP over TLS. Do not use your regular Gmail password.
3. (Optional) Configure Telegram notifications by setting `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` as environment variables.
4. Run with Python 3:

   ```sh
   python3 telegram.py
   ```

   The server listens on port `8080` by default. Set `PORT` to change it.

For example:

```sh
export SMTP_USERNAME='your-sender@gmail.com'
export SMTP_APP_PASSWORD='your-google-app-password'
python3 telegram.py
```

Keep credentials in environment variables or your host's secret manager; never commit them. Make the site text and image description easy to change in [`site_content.json`](site_content.json), and keep the disclosure accurate if you edit it. Direct requests to `/image.jpg` also trigger configured notifications.

## Routes

- `/` — page with the disclosure and image button
- `/image.jpg` — the replaceable JPEG; requesting it triggers configured timestamp notifications
- `/site_content.json` — editable page copy

This is a minimal example, not a production hosting/security setup.