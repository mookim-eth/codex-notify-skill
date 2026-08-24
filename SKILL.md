---
name: notify
description: Send a Telegram notification, optionally with an image, when the user asks to be notified after a task completes, requests a Telegram completion or status message, says “完成后通知我”, “Telegram 通知我”, or “notify me when done”.
---

# Notify

Send one status message through this skill's bundled `scripts/notify.py`. The
optional `--image` sends a local image as a Telegram photo with the message as
its caption.

## Workflow

1. Finish the requested task and complete its relevant verification before
   notifying.
2. Write an accurate, self-contained plain-text message. Do not claim success
   if the task failed or remains blocked; state the actual terminal status.
3. Resolve `scripts/notify.py` relative to this `SKILL.md`, then pass the
   complete message as one quoted argument:

   ```bash
   python3 <skill-directory>/scripts/notify.py "任务已完成：简要说明结果"
   python3 <skill-directory>/scripts/notify.py --image /path/to/qr.png "请扫码登录"
   ```

4. Confirm that the command succeeded. If it fails, report the notification
   failure without exposing credentials.

Do not set a Telegram `parse_mode`; messages and captions are plain text. Keep
the message non-empty and at most 4,000 characters (or 1,024 characters when
sending an image). The image must be a non-empty local file. Read credentials
only at runtime from `/etc/litellm-log-agent.env`; never print, copy, or store
them elsewhere.

Use `--dry-run` only to validate the message and credential availability
without sending:

```bash
python3 <skill-directory>/scripts/notify.py --dry-run "测试通知"
python3 <skill-directory>/scripts/notify.py --dry-run --image /path/to/qr.png "测试图片通知"
```
