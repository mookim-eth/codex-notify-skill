# Codex Notify Skill

A small Codex skill that sends a plain-text Telegram notification when a task
finishes. It can also attach a local image.

The repository contains no credentials. The script reads the Telegram bot
token and chat ID at runtime from `/etc/litellm-log-agent.env` and deliberately
avoids including the token-bearing request URL in errors.

## Install

Ask Codex to install the skill from this repository with `$skill-installer`, or
install it manually for the current user:

```bash
git clone https://github.com/mookim-eth/codex-notify-skill.git \
  "$HOME/.agents/skills/notify"
```

Codex detects skill changes automatically. Restart Codex if the skill does not
appear.

## Configure Telegram credentials

Create a Telegram bot with BotFather and obtain the target chat ID. Store both
values only on the machine that will send notifications:

```bash
sudo install -m 600 /dev/null /etc/litellm-log-agent.env
sudoedit /etc/litellm-log-agent.env
```

Add these two lines with your own values:

```dotenv
TELEGRAM_APIKEY=replace_with_bot_token
TELEGRAM_CHATID=replace_with_chat_id
```

Do not commit this file or paste real credentials into prompts, issues, logs,
or screenshots.

## Verify

Validate the installation and credential availability without sending:

```bash
python3 "$HOME/.agents/skills/notify/scripts/notify.py" \
  --dry-run "测试通知"
```

Send a test notification:

```bash
python3 "$HOME/.agents/skills/notify/scripts/notify.py" \
  "部署完成：notify skill 已可用"
```

Then invoke it from Codex with a prompt such as:

```text
$notify 完成当前任务后，通过 Telegram 通知我。
```

Messages are plain text and limited to 4,000 characters. Image captions are
limited to 1,024 characters.

## Requirements

- Codex CLI or another host that supports Agent Skills
- Python 3.10 or newer
- Outbound HTTPS access to `api.telegram.org`

## License

MIT
