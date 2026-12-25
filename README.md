# Image View Notifier

A small Python web server that displays a page and records a UTC timestamp when a visitor chooses **Show image**. Visitors are told before loading the image that the request sends a timestamp to the configured Telegram chat. No IP addresses, browser details, or other visitor identifiers are collected by the app.

## Setup

1. Put a JPEG image in the repository root named `image.jpg`. Replace it with any JPG/JPEG you want to serve; keep that filename.
2. (Optional) Configure Telegram notifications by setting `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` as environment variables. The bot sends only the UTC timestamp. Without these settings, the image page still works but no Telegram message is sent.
3. Run with Python 3:

   ```sh
   python3 telegram.py
   ```

   The server listens on port `8080` by default. Set `PORT` to change it.

For example:

```sh
export TELEGRAM_BOT_TOKEN='your-bot-token'
export TELEGRAM_CHAT_ID='your-chat-id'
python3 telegram.py
```

Keep bot credentials in environment variables or your host's secret manager; never commit them. Make the site text and image description easy to change in [`site_content.json`](site_content.json). Keep the disclosure accurate if you edit it. Direct requests to `/image.jpg` also trigger a timestamp notification.

## Routes

- `/` — page with the disclosure and image button
- `/image.jpg` — the replaceable JPEG; requesting it triggers a timestamp notification when Telegram is configured
- `/site_content.json` — editable page copy

This is a minimal example, not a production hosting/security setup.