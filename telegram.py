#!/usr/bin/env python3
"""Serve a consent-based JPG view page and email view timestamps."""
import argparse
import json
import os
import smtplib
import sys
from datetime import datetime, timezone
from email.message import EmailMessage
from email.utils import parseaddr
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", "8080"))
IMAGE_BYTES = b""
EMAIL_RECIPIENT = ""
SITE_CONTENT = {}


class NotificationError(Exception):
    """Raised when the configured mail service cannot send an alert."""


def send_view_email(timestamp):
    username = os.environ["SMTP_USERNAME"]
    app_password = os.environ["SMTP_APP_PASSWORD"]
    message = EmailMessage()
    message["Subject"] = "Image viewed"
    message["From"] = username
    message["To"] = EMAIL_RECIPIENT
    message.set_content(f"UTC timestamp: {timestamp}\n")
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=8) as smtp:
            smtp.login(username, app_password)
            smtp.send_message(message)
    except (smtplib.SMTPException, OSError) as error:
        raise NotificationError from error


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Avoid logging visitor addresses or request details.
        pass

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ("/", "/index.html"):
            self.serve_file(ROOT / "index.html", "text/html; charset=utf-8")
        elif path == "/site_content.json":
            content = dict(SITE_CONTENT)
            content["recipient"] = EMAIL_RECIPIENT
            self.send_bytes(json.dumps(content).encode("utf-8"), "application/json; charset=utf-8")
        else:
            self.send_error(404)

    def do_POST(self):
        if urlsplit(self.path).path != "/view":
            self.send_error(404)
            return
        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        try:
            send_view_email(timestamp)
        except NotificationError:
            print("Email notification failed; check network and Gmail app-password settings.", file=sys.stderr)
            self.send_error(502, "The email notification could not be sent. Please try again later.")
            return
        self.send_bytes(IMAGE_BYTES, "image/jpeg")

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


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True, help="path to a JPG or JPEG to serve")
    parser.add_argument("--email", required=True, help="recipient for timestamp-only view emails")
    args = parser.parse_args()
    args.image = Path(args.image).expanduser().resolve()
    if args.image.suffix.lower() not in (".jpg", ".jpeg"):
        parser.error("--image must be a .jpg or .jpeg file")
    if not args.image.is_file():
        parser.error(f"image file not found: {args.image}")
    recipient = parseaddr(args.email)[1]
    if recipient != args.email or "@" not in recipient or any(c in recipient for c in "\r\n"):
        parser.error("--email must be one valid email address")
    if not os.environ.get("SMTP_USERNAME") or not os.environ.get("SMTP_APP_PASSWORD"):
        parser.error("set SMTP_USERNAME and SMTP_APP_PASSWORD for the sending Gmail account")
    return args


def main():
    global EMAIL_RECIPIENT, IMAGE_BYTES, SITE_CONTENT
    args = parse_args()
    try:
        IMAGE_BYTES = args.image.read_bytes()
        SITE_CONTENT = json.loads((ROOT / "site_content.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"Could not load image or site_content.json: {error}") from error
    if not IMAGE_BYTES:
        raise SystemExit("The image file is empty")
    EMAIL_RECIPIENT = args.email
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Serving page at http://localhost:{PORT}/")
    server.serve_forever()


if __name__ == "__main__":
    main()
