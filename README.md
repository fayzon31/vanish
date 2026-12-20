<div align="center">

# Vanish

**Clean up your Discord DMs in minutes.**

Vanish deletes your own messages from any direct message or group chat.
It's a single Python file, needs nothing to install, and respects Discord's rate limits.

![Python](https://img.shields.io/badge/python-3.8%2B-8b5cf6)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-8b5cf6)
![Dependencies](https://img.shields.io/badge/dependencies-none-8b5cf6)
![License](https://img.shields.io/badge/license-MIT-8b5cf6)

[العربية](README.ar.md)

### ▶ To start, just double-click `start.bat`

</div>

---

```
  ██╗   ██╗ █████╗ ███╗   ██╗██╗███████╗██╗  ██╗
  ██║   ██║██╔══██╗████╗  ██║██║██╔════╝██║  ██║
  ██║   ██║███████║██╔██╗ ██║██║███████╗███████║
  ╚██╗ ██╔╝██╔══██║██║╚██╗██║██║╚════██║██╔══██║
   ╚████╔╝ ██║  ██║██║ ╚████║██║███████║██║  ██║
    ╚═══╝  ╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝╚══════╝╚═╝  ╚═╝

   1   Sign in ──────────────────────────────────────
  ✓  Signed in as Alex  @alex  ·  39 open DMs

   2   Choose a conversation ────────────────────────
  › Conversation: 1234567890123456789

   3   Scan ─────────────────────────────────────────
  Read       2,140 messages
  ├ Yours           812   will be deleted
  ├ Your calls       24   call/system messages; Discord blocks deleting these
  └ Theirs        1,304   only the other person can delete these

   4   Delete ───────────────────────────────────────
  Deleting  ████████████░░░░░░░░░░░░  406/812  50%  41/min  ETA 9:20
```

## Features

- **Three steps:** paste your token, pick the conversation, confirm.
- **Pick a chat any way you like:** a channel ID, a DM link, the other person's username, or choose from a list.
- **Scans before it deletes.** You see how many messages are yours, how many are calls, and how many belong to the other person, before anything is removed.
- **Paces itself to the rate limit.** Vanish reads Discord's rate-limit headers and runs as fast as Discord allows, without guessing a fixed delay.
- **Recovers on its own.** Temporary server and network errors are retried, and every failure is reported witho its reason.

- **Private by design.** Your token is read once, kept in memory, and never written anywhere. The log file holds message IDs and error codes only.
- **Filters:** by date range, by text, or a dry run that deletes nothing.
- **Nothing to install.** It uses only the Python standard library.

## Requirements

- Python 3.8 or newer ([download](https://www.python.org/downloads/)). On Windows, tick **"Add python.exe to PATH"** during setup.

## Quick start

**Windows:** double-click **`start.bat`**. That's the only file you need to open. Don't run the other files.

#(macOS / Linux:**

```bash
python3 vanish.py
```

Then follow the three steps on screen:

1. **Paste your token.** The input is hidden while you type or paste.
2. **Choose the conversation.** Paste a channel ID, a DM link, or the username. Type `list` to pick from your open DMs.
3. **Type `DELETE`** to confirm. A progress bar shows the count, speed and time left.

## Getting your token

Your token works like a password: anyone who has it controls your account. Never share it or paste it anywhere except Vanish.

1. Open [discord.com/app](https://discord.com/app) in a browser and log in.
2. Press `F12` and open the **Network** tab.
3. Click any conversation, then click a request to `api/v9` in the list.
4. Under **Request Headers**, copy the value of `authorization`.

If you think your token has leaked, change your Discord password. This signs out every session and makes the old token useless.

## Getting a channel ID

- **Easiest:** open the DM in a browser. The last number in the address bar is the channel ID, as in `discord.com/channels/@me/`**`1234567890123456789`**. You can also paste the whole link.
- **In the app:** turn on *Settings → Advanced → Developer Mode*, then right-click the DM and choose **Copy Channel ID**.

## Command-line options

Run without options for the guided mode. Options skip the questions:

| Option | What it does |
|---|---|
| `--user NAME` | Clean the DM with this username |
| `--channel ID` | Clean this channel ID or DM link (can be repeated) |
| `--all` | Clean every open DM |
| `--after YYYY-MM-DD` | Only messages after this date |
| `--before YYYY-MM-DD` | Only messages before this date |
| `--contains TEXT` | Only messages that contain this text |
| `--dry-run` | Show what would be deleted, delete nothing |
| `--verbose` | Print every deleted message |
| `--yes` | Skip the confirmation prompt |
| `--delay SECONDS` | Minimum pause between deletes (default `0.25`) |

You can also set the token in the `DISCORD_TOKEN@ environment variable instead of pasting it.

```bash
python vanish.py --user someone --after 2024-01-01 --dry-run
```

## FAQ

**Why are some messages still there?**
Discord only lets you delete your own messages. The other person's messages, and call messages ("started a call"), can't be deleted by anyone else. The scan shows how manny of each there are.

**How fast is it?**
About 40 to 60 messages a minute. Discord sets this limit for each conversation, and no tool can go faster without getting blocked.

**Is it safe to stop halfway?**
Yes. Press `Ctrl+C`. Messages already deleted stay deleted, and the next run only finds what's left.

**The window shows strange characters.**
Use Windows Terminal (the default on Windows 11) or any modern terminal. To turn colours off, set `NO_COLOR=1`.

## Privacy: runs on your device only

- Vanish runs entirely on your own computer.
- It talks only to Discord's official API (`discord.com`), the same one the Discord app uses. It sends nothing to the developer or to any other server, and has no analytics or tracking.
- Your token stays in memory while the tool runs and is never saved to a file.
- The code is one readable file, [`vanish.py`](vanish.py), so you can check all of this yourself.

## Files

| File | What it is |
|---|---|
| `start.bat` | **Double-click this to start.** |
| `vanish.py` | The tool itself |
| `HOW-TO-USE.txt` | Short instructions in English and Arabic |
| `README.md` / `README.ar.md` | This guide |
| `CHANGELOG.md` | Version history |
| `LICENSE` | MIT license |

## Contact the developer

Questions, bugs or ideas? Get in touch:

- **Discord:** `rru.1`
- **Instagram:** [@riyad__31mh](https://www.instagram.com/riyad__31mh/)

## Disclaimer

Vanish is not affiliated with, endorsed by, or connected to Discord Inc.
Automating a user account ("self-bot") goes against [Discord's Terms of Service](https://discord.com/terms) and can get an account suspended. You use this tool at your own risk.
Deleted messages can't be recovered.

## License

[MIT](LICENSE)
