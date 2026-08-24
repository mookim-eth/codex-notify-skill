#!/usr/bin/env python3
"""Send one Telegram notification using local credentials."""

from __future__ import annotations

import argparse
import json
import mimetypes
import secrets
import sys
import urllib.parse
import urllib.request
from pathlib import Path


ENV_FILE = Path("/etc/litellm-log-agent.env")
MAX_MESSAGE_LENGTH = 4000
MAX_CAPTION_LENGTH = 1024


def load_key_value_file(path: Path) -> dict[str, str]:
    """Load a simple KEY=VALUE credential file."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise RuntimeError(
            f"cannot read Telegram credential file: {type(exc).__name__}"
        ) from exc

    values: dict[str, str] = {}
    for raw in lines:
        raw = raw.strip()
        if not raw or raw.startswith("#") or "=" not in raw:
            continue
        key, value = raw.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def validate_message(message: str) -> None:
    if not message.strip():
        raise ValueError("message must not be empty")
    if len(message) > MAX_MESSAGE_LENGTH:
        raise ValueError(f"message must be at most {MAX_MESSAGE_LENGTH} characters")


def validate_image(image: Path | None, message: str) -> None:
    if image is None:
        return
    if len(message) > MAX_CAPTION_LENGTH:
        raise ValueError(
            f"message must be at most {MAX_CAPTION_LENGTH} characters when sending an image"
        )
    if not image.is_file():
        raise ValueError(f"image file not found: {image}")
    if not image.stat().st_size:
        raise ValueError("image file must not be empty")


def load_credentials(path: Path = ENV_FILE) -> tuple[str, str]:
    values = load_key_value_file(path)
    token = values.get("TELEGRAM_APIKEY", "")
    chat_id = values.get("TELEGRAM_CHATID", "")
    if not token or not chat_id:
        raise RuntimeError("TELEGRAM_APIKEY or TELEGRAM_CHATID is missing")
    return token, chat_id


def send_notification(
    message: str, token: str, chat_id: str, image: Path | None = None
) -> None:
    if image is None:
        endpoint = "sendMessage"
        body = urllib.parse.urlencode(
            {
                "chat_id": chat_id,
                "text": message,
                "disable_web_page_preview": "true",
            }
        ).encode("utf-8")
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
    else:
        endpoint = "sendPhoto"
        boundary = f"----codex-notify-{secrets.token_hex(16)}"
        filename = image.name.replace('"', "'").replace("\r", "").replace("\n", "")
        mime = mimetypes.guess_type(filename)[0] or "application/octet-stream"

        def field(name: str, value: str) -> bytes:
            return (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
                f"{value}\r\n"
            ).encode("utf-8")

        body = b"".join(
            (
                field("chat_id", chat_id),
                field("caption", message),
                (
                    f"--{boundary}\r\n"
                    f'Content-Disposition: form-data; name="photo"; filename="{filename}"\r\n'
                    f"Content-Type: {mime}\r\n\r\n"
                ).encode("utf-8"),
                image.read_bytes(),
                f"\r\n--{boundary}--\r\n".encode("ascii"),
            )
        )
        headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/{endpoint}",
        data=body,
        headers=headers,
    )

    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            result = json.loads(response.read())
    except Exception as exc:
        # Never include the request or URL in an error: the URL contains the bot token.
        raise RuntimeError(f"Telegram send failed: {type(exc).__name__}") from exc

    if not isinstance(result, dict) or not result.get("ok"):
        raise RuntimeError("Telegram API returned ok=false")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Send one Telegram notification, optionally with an image.",
    )
    parser.add_argument(
        "message", help="non-empty plain-text message, up to 4000 characters"
    )
    parser.add_argument(
        "--image",
        type=Path,
        help="optional image file to send with the message as a Telegram photo",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="validate the message and credential availability without sending",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        validate_message(args.message)
        validate_image(args.image, args.message)
        token, chat_id = load_credentials()
        if args.dry_run:
            print("Dry run passed: message and Telegram credentials are available.")
            return 0
        send_notification(args.message, token, chat_id, args.image)
    except (RuntimeError, ValueError) as exc:
        print(f"notify: {exc}", file=sys.stderr)
        return 1

    print("Telegram notification sent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
