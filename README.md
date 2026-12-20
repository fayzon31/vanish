<div align="center">

<img src="assets/banner.svg" alt="Vanish — Discord DM Cleaner" width="100%" />

<br/><br/>

# Vanish

**Clean up your Discord DMs and group chats in minutes — fast, private, zero dependencies.**

[![Release](https://img.shields.io/github/v/release/maycalmrdem-star/vanish?style=for-the-badge&color=8b5cf6&label=Release)](https://github.com/maycalmrdem-star/vanish/releases/latest)
[![Python](https://img.shields.io/badge/Python-3.8%2B-8b5cf6?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Dependencies](https://img.shields.io/badge/Dependencies-None-22c55e?style=for-the-badge)](#privacy-runs-on-your-device-only)
[![License](https://img.shields.io/badge/License-MIT-8b5cf6?style=for-the-badge)](LICENSE)

[**Download v1.0.0**](https://github.com/maycalmrdem-star/vanish/releases/latest) · [**Quick Start**](#quick-start) · [**CLI Options**](#command-line-options) · [**Privacy**](#privacy-runs-on-your-device-only) · [**العربية**](README.ar.md)

</div>

---

<div align="center">
  <img src="assets/preview.svg" alt="Vanish Terminal UI Preview" width="880" />
</div>

<br/>

> **Windows users:** Double-click **`start.bat`**. That's the only file you need to open.

---

## Why Vanish?

| | Feature | Details |
|---|---|---|
| **1** | **Guided 3-Step Flow** | Paste your token, pick a DM or group chat, and type `DELETE` to confirm. |
| **2** | **Flexible Chat Selection** | Target by Channel ID, DM link, username, or pick interactively from `list`. |
| **3** | **Scan Before Deleting** | Preview exact counts of your messages, call/system messages, and the other user's messages before anything is touched. |
| **4** | **Rate-Limit Aware** | Reads Discord's `X-RateLimit` headers dynamically so it runs as fast as Discord allows without fixed-delay guesswork. |
| **5** | **Auto-Retry & Logs** | Retries temporary network/server errors automatically and logs only message IDs and error codes. |
| **6** | **Smart Filters & Dry Run** | Filter by `--after`, `--before`, or `--contains`, or test safely with `--dry-run`. |
| **7** | **Zero Dependencies** | One readable Python file ([`vanish.py`](vanish.py)) using only the Python standard library. |

---

## Quick Start

### Requirements
- **Python 3.8+** ([python.org/downloads](https://www.python.org/downloads/)) — on Windows, tick **"Add python.exe to PATH"** during installation.

### Run
- **Windows:** Double-click **`start.bat`**.
- **macOS / Linux:**
  ```bash
  python3 vanish.py
  ```

Follow the three prompts on screen:
1. **Paste your token** (hidden while typing/pasting).
2. **Choose the conversation** (Channel ID, DM link, username, or `list`).
3. **Type `DELETE`** to begin. Press `Ctrl+C` anytime to pause safely.

---

<details>
<summary><strong>How to get your Discord token</strong> (click to expand)</summary>

> Your token works like a password: anyone with it controls your account. Never share it or paste it anywhere except Vanish.

1. Open [discord.com/app](https://discord.com/app) in a browser and log in.
2. Press `F12` and open the **Network** tab.
3. Click any conversation, then select a request to `api/v9`.
4. Under **Request Headers**, copy the value of `authorization`.

*If you ever think your token leaked, change your Discord password immediately to invalidate all active sessions.*

</details>

<details>
<summary><strong>How to get a Channel ID</strong> (click to expand)</summary>

- **Browser (easiest):** Open the DM in your browser. The last number in the URL (`discord.com/channels/@me/1234567890123456789`) is the Channel ID — or paste the entire link.
- **Discord App:** Enable *Settings → Advanced → Developer Mode*, right-click the DM, and choose **Copy Channel ID**.

</details>

---

## Command-Line Options

Run `vanish.py` without flags for interactive mode, or pass flags to automate:

| Option | Description |
|---|---|
| `--user NAME` | Clean the DM with this username |
| `--channel ID` | Clean this channel ID or DM link (repeatable) |
| `--all` | Clean every open DM |
| `--after YYYY-MM-DD` | Only messages after this date |
| `--before YYYY-MM-DD` | Only messages before this date |
| `--contains TEXT` | Only messages containing this text |
| `--dry-run` | Preview what would be deleted without deleting |
| `--verbose` | Print every deleted message |
| `--yes` | Skip the confirmation prompt |
| `--delay SECONDS` | Minimum pause between deletes (default `0.25`) |

You can also pass the token via `DISCORD_TOKEN`:

```bash
python vanish.py --user someone --after 2024-01-01 --dry-run
```

---

## Privacy: runs on your device only

- Runs **100% locally** on your machine.
- Talks **only** to Discord's official API (`discord.com`) — zero telemetry, analytics, or third-party servers.
- Your token stays in memory while running and is **never** written to disk.
- Everything lives in one auditable file: [`vanish.py`](vanish.py).

---

## FAQ

<details>
<summary><strong>Why are some messages still there?</strong></summary>

Discord only allows deleting your own messages. The other person's messages and system/call messages ("started a call") cannot be deleted by anyone else. Vanish's scan shows the exact breakdown beforehand.

</details>

<details>
<summary><strong>How fast is it?</strong></summary>

Typically **40–60 messages per minute**, which is the rate limit Discord enforces per conversation.

</details>

<details>
<summary><strong>Is it safe to stop halfway?</strong></summary>

Yes. Press `Ctrl+C`. Already-deleted messages stay deleted, and the next run picks up what remains.

</details>

<details>
<summary><strong>The terminal shows strange characters</strong></summary>

Use **Windows Terminal** (default on Windows 11) or any modern terminal. To disable colors, set `NO_COLOR=1`.

</details>

---

## Files

| File | Purpose |
|---|---|
| `start.bat` | **One-click Windows launcher** |
| [`vanish.py`](vanish.py) | Single-file CLI tool (stdlib only) |
| [`HOW-TO-USE.txt`](HOW-TO-USE.txt) | Quick instructions in English & Arabic |
| [`README.md`](README.md) / [`README.ar.md`](README.ar.md) | Documentation (EN / AR) |
| [`CHANGELOG.md`](CHANGELOG.md) | Release history |
| [`LICENSE`](LICENSE) | MIT License |

---

## Contact & Disclaimer

- **Discord:** `rru.1` · **Instagram:** [@riyad__31mh](https://www.instagram.com/riyad__31mh/)

> Vanish is not affiliated with, endorsed by, or connected to Discord Inc. Automating a user account ("self-bot") violates [Discord's Terms of Service](https://discord.com/terms) and may result in account suspension. Use at your own risk. Deleted messages cannot be recovered.

<div align="center">
  <sub>Licensed under the <a href="LICENSE">MIT License</a></sub>
</div>
