#!/usr/bin/env python3
"""Serve a disclosed image-view page with optional timestamp-only alerts."""
import json
import os
import smtplib
import sys
from datetime import datetime, timezone
from email.message import EmailMessage
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", "8080"))
EMAIL_RECIPIENT = "bugshrine@gmail.com"


def notify_telegram(timestamp):
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return
    payload = json.dumps({"chat_id": chat_id, "text": timestamp}).encode("utf-8")
    request = Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=8):
            pass
    except (URLError, TimeoutError, OSError):
        print("Telegram notification failed; check network and bot settings.", file=sys.stderr)


def notify_email(timestamp):
    username = os.environ.get("SMTP_USERNAME")
    app_password = os.environ.get("SMTP_APP_PASSWORD")
    if not username or not app_password:
        return
    message = EmailMessage()
    message["Subject"] = "Image viewed"
    message["From"] = username
    message["To"] = EMAIL_RECIPIENT
    message.set_content(f"UTC timestamp: {timestamp}\n")
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=8) as smtp:
            smtp.login(username, app_password)
            smtp.send_message(message)
    except (smtplib.SMTPException, TimeoutError, OSError):
        print("Email notification failed; check network and Gmail app-password settings.", file=sys.stderr)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Avoid logging visitor addresses or request details.
        pass

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ("/", "/index.html"):
            self.serve_file(ROOT / "index.html", "text/html; charset=utf-8")
        elif path == "/site_content.json":
            self.serve_file(ROOT / "site_content.json", "application/json; charset=utf-8")
        elif path == "/image.jpg":
            image_path = ROOT / "image.jpg"
            try:
                image = image_path.read_bytes()
            except OSError:
                self.send_error(404, "Add a JPEG named image.jpg to the repository root")
                return
            timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            self.send_bytes(image, "image/jpeg")
            notify_email(timestamp)
            notify_telegram(timestamp)
        else:
            self.send_error(404)

    def serve_file(self, path, content_type):
        try:
            data = path.read_bytes()
        except OSError:
            self.send_error(404)
            return
        self.send_bytes(data, content_type)

    def send_bytes(self, data, content_type):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
