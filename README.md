# Image View Notifier

A small Python educational demo that accepts a JPG/JPEG file and a recipient email, then serves a page where viewers can choose to load the image. Before the button is enabled, the page discloses that the UTC view timestamp will be emailed to the address provided at startup. No IP address, browser details, or other visitor identifiers are collected by the app.

The JPG itself does not contain tracking code and is not modified. The timestamp is sent only when a viewer chooses the disclosed button. The image is returned after the email succeeds; failed email delivery is reported instead of silently ignored.

## Requirements

- Python 3.9+
- A Gmail sender account with an App Password (Google account 2-Step Verification must be enabled)

## Run

Set credentials for the **sending** Gmail account. The recipient does not need to log in. Do not use the recipient's password or commit credentials.

```sh
export SMTP_USERNAME='your-sender@gmail.com'
read -r -s -p 'Gmail App Password: ' SMTP_APP_PASSWORD
echo
export SMTP_APP_PASSWORD
python3 telegram.py --image /path/to/any-image.jpg --email recipient@example.com
```

The page listens on port `8080` by default; set `PORT` to change it. Open `http://localhost:8080/` locally, or use the public URL of your hosting provider when deployed. To run remotely, use a host that supports long-running Python web servers and configure the SMTP environment variables there as secrets.

## Edit page text

Edit [`site_content.json`](site_content.json). Keep the `notice` accurate and retain `{recipient}` so the runtime can show the selected destination. Supported image input is `.jpg` or `.jpeg`; the app serves it as-is and does not create a hidden or self-tracking image.

## Routes

- `GET /` — disclosed page
- `GET /site_content.json` — page text and configured email recipient
- `POST /view` — sends the timestamp email and returns the image

This is a minimal educational example, not a production hosting/security setup.