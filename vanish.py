#!/usr/bin/env python3
"""
Vanish - delete your own messages from Discord direct messages.

Single file, Python standard library only. See README.md for usage.

Vanish is not affiliated with or endorsed by Discord. Automating a user
account goes against Discord's Terms of Service. Use at your own risk.
"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone

VERSION = "1.0.0"
API = "https://discord.com/api/v9"
DISCORD_EPOCH_MS = 1420070400000
# System message types Discord never lets anyone delete (per the Discord API docs):
# 1/2 recipient add/remove, 3 call, 4/5 group name/icon change,
# 14-17 guild discovery notices, 21 thread starter.
UNDELETABLE_TYPES = {1, 2, 3, 4, 5, 14, 15, 16, 17, 21}
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)
ID_RE = re.compile(r"^\d{15,22}$")
LINK_RE = re.compile(r"channels/(?:@me|\d+)/(\d{15,22})")

# ---------------------------------------------------------------- terminal UI

RESET = "\x1b[0m"
BOLD = "\x1b[1m"
ACCENT = "\x1b[38;2;139;92;246m"
CHIP = "\x1b[48;2;139;92;246m\x1b[38;2;255;255;255m"
MUTED = "\x1b[38;2;128;132;142m"
RED = "\x1b[38;2;239;68;68m"
GREEN = "\x1b[38;2;74;222;128m"
YELLOW = "\x1b[38;2;250;204;21m"
BAR_WIDTH = 24

LOGO = [
    "██╗   ██╗ █████╗ ███╗   ██╗██╗███████╗██╗  ██╗",
    "██║   ██║██╔══██╗████╗  ██║██║██╔════╝██║  ██║",
    "██║   ██║███████║██╔██╗ ██║██║███████╗███████║",
    "╚██╗ ██╔╝██╔══██║██║╚██╗██║██║╚════██║██╔══██║",
    " ╚████╔╝ ██║  ██║██║ ╚████║██║███████║██║  ██║",
    "  ╚═══╝  ╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝╚══════╝╚═╝  ╚═╝",
]
LOGO_SHADES = [(216, 205, 254), (196, 181, 253), (175, 150, 251),
               (157, 120, 249), (139, 92, 246), (124, 58, 237)]


def fmt_duration(seconds: float) -> str:
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02}:{s:02}" if h else f"{m}:{s:02}"


class UI:
    def __init__(self):
        if os.name == "nt":
            os.system("")  # turns on ANSI escape handling in the Windows console
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(encoding="utf-8")
        # NO_COLOR only turns colours off; live progress stays on in a real terminal.
        self.tty = sys.stdout.isatty()
        self.color = self.tty and not os.environ.get("NO_COLOR")
        cols = shutil.get_terminal_size((80, 24)).columns
        self.width = max(30, min(cols - 4, 68))
        self._live = False
        if self.tty:
            sys.stdout.write("\x1b]0;Vanish\x07")  # window title

    # --- basics
    def paint(self, text: str, *codes: str) -> str:
        if not self.color or not codes:
            return text
        return "".join(codes) + text + RESET

    def _end_live(self):
        if self._live:
            sys.stdout.write("\r\x1b[K")
            self._live = False

    def live(self, text: str):
        """A line that redraws in place (counters, progress bar)."""
        if not self.tty:
            return
        sys.stdout.write("\r\x1b[K" + text)
        sys.stdout.flush()
        self._live = True

    def line(self, text: str = ""):
        self._end_live()
        print(text, flush=True)

    def keep_live(self):
        """Leave the current live line (e.g. a finished progress bar) on screen."""
        if self._live:
            sys.stdout.write("\n")
            sys.stdout.flush()
            self._live = False

    # --- components
    def header(self):
        self.line()
        if self.width >= 46:
            for row, (r, g, b) in zip(LOGO, LOGO_SHADES):
                self.line("  " + self.paint(row, f"\x1b[38;2;{r};{g};{b}m"))
        else:
            self.line("  " + self.paint("VANISH", BOLD, ACCENT))
        self.line()
        self.line("  " + self.paint("Discord DM cleaner", BOLD) + self.paint(f"  ·  v{VERSION}", MUTED))
        self.line("  " + self.paint("Deletes only your own messages. Your token is never saved.", MUTED))

    def step(self, n: int, title: str):
        rule = "─" * max(self.width - len(title) - 6, 3)
        self.line()
        self.line("  " + self.paint(f" {n} ", CHIP, BOLD) + "  " + self.paint(title, BOLD)
                  + " " + self.paint(rule, MUTED))
        self.line()

    def section(self, title: str):
        title = title if len(title) < self.width - 8 else title[: self.width - 9] + "…"
        rule = "─" * max(self.width - len(title) - 1, 3)
        self.line()
        self.line("  " + self.paint(title, BOLD) + " " + self.paint(rule, MUTED))

    def box(self, rows: list, color: str = MUTED):
        inner = self.width - 2
        self.line("  " + self.paint("┌" + "─" * inner + "┐", color))
        for plain, styled in rows:
            pad = max(inner - 2 - len(plain), 0)
            side = self.paint("│", color)
            self.line(f"  {side}  {styled}{' ' * pad}{side}")
        self.line("  " + self.paint("└" + "─" * inner + "┘", color))

    def field(self, label: str, value: str):
        self.line("  " + self.paint(f"{label:<11}", MUTED) + value)

    def tree(self, rows: list):
        """rows: (label, count, note, colour)."""
        for i, (label, count, note, color) in enumerate(rows):
            branch = "└" if i == len(rows) - 1 else "├"
            num = self.paint(f"{count:>7,}", BOLD, color) if count else self.paint(f"{count:>7,}", MUTED)
            self.line(f"  {self.paint(branch, MUTED)} {label:<12}{num}   {self.paint(note, MUTED)}")

    def ok(self, msg: str):
        self.line("  " + self.paint("✓", GREEN, BOLD) + "  " + msg)

    def warn(self, msg: str):
        self.line("  " + self.paint("!", YELLOW, BOLD) + "  " + msg)

    def note(self, msg: str):
        self.line("  " + self.paint("·", MUTED) + "  " + self.paint(msg, MUTED))

    def fail(self, msg: str, hint: str | None = None):
        self.line()
        self.line("  " + self.paint("✕", RED, BOLD) + "  " + self.paint(msg, RED))
        if hint:
            self.line("     " + self.paint(hint, MUTED))
        self.line()
        sys.exit(1)

    def ask(self, text: str) -> str:
        self._end_live()
        try:
            return input("  " + self.paint("›", ACCENT, BOLD) + " " + text).strip()
        except EOFError:
            raise KeyboardInterrupt

    def secret(self, text: str) -> str:
        self._end_live()
        sys.stdout.write("  " + self.paint("›", ACCENT, BOLD) + " " + text)
        sys.stdout.flush()
        return getpass.getpass("")

    def progress(self, label: str, done: int, total: int, started: float):
        frac = done / total if total else 1
        filled = int(BAR_WIDTH * frac)
        bar = self.paint("█" * filled, ACCENT) + self.paint("░" * (BAR_WIDTH - filled), MUTED)
        elapsed = time.time() - started
        eta = elapsed / done * (total - done) if done else 0
        rate = done / elapsed * 60 if elapsed > 0 else 0
        self.live(
            f"  {self.paint(label, ACCENT)}  {bar}  {self.paint(f'{done:,}/{total:,}', BOLD)}  "
            + self.paint(f"{int(frac * 100)}%  {rate:,.0f}/min  ETA {fmt_duration(eta)}", MUTED)
        )

    def preview(self, msg: dict) -> str:
        room = max(self.width - 24, 16)
        text = (msg.get("content") or "").replace("\n", " ").strip()
        if not text:
            return self.paint("<attachment>", MUTED)
        return text if len(text) <= room else text[: room - 1] + "…"


# ---------------------------------------------------------------- run log

def log_folder() -> str:
    """Per-user data folder, so logs never end up inside the project folder."""
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(base, "Vanish", "logs")
    base = os.environ.get("XDG_STATE_HOME") or os.path.join(os.path.expanduser("~"), ".local", "state")
    return os.path.join(base, "vanish", "logs")


class RunLog:
    """Diagnostic log: message IDs and error codes only, never content or token."""

    def __init__(self):
        folder = log_folder()
        os.makedirs(folder, exist_ok=True)
        self.path = os.path.join(folder, datetime.now().strftime("run-%Y%m%d-%H%M%S.log"))
        self._f = open(self.path, "w", encoding="utf-8")

    def write(self, text: str):
        self._f.write(text + "\n")
        self._f.flush()

    def close(self):
        self._f.close()


# ---------------------------------------------------------------- helpers

def snowflake_from_date(dt: datetime) -> int:
    ms = int(dt.timestamp() * 1000)
    return max(ms - DISCORD_EPOCH_MS, 0) << 22


def date_from_snowflake(sf: int) -> datetime:
    return datetime.fromtimestamp(((sf >> 22) + DISCORD_EPOCH_MS) / 1000, tz=timezone.utc)


def msg_time(msg: dict) -> str:
    return date_from_snowflake(int(msg["id"])).strftime("%Y-%m-%d %H:%M")


def parse_date(text: str) -> datetime:
    try:
        return datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid date: {text} (use YYYY-MM-DD)")


def clean_token(raw: str) -> str:
    """Strip whitespace, quotes, an 'Authorization:' prefix and terminal paste markers."""
    token = re.sub(r"\x1b\[20[01]~", "", raw)  # bracketed-paste markers
    token = re.sub(r"^\s*[\"']?\s*authorization\s*:\s*", "", token, flags=re.I)
    return re.sub(r"[^A-Za-z0-9._\-]", "", token)  # a token only holds these characters


def token_hint(token: str) -> str:
    """Explain a likely rejection without ever printing the token."""
    if token.count(".") != 2:
        return (f"It has {len(token)} characters and {token.count('.')} dots; a user token "
                "has 2 dots. Copy the full Authorization value again.")
    return "The token may have expired. Log in to Discord again and copy a fresh one."


def error_reason(status: int, data) -> str:
    if isinstance(data, dict):
        code, text = data.get("code"), data.get("message") or ""
        return f"{status} · {code} {text}".strip() if code else f"{status} · {text}".strip()
    return str(status)


# ---------------------------------------------------------------- Discord API

class Discord:
    def __init__(self, token: str, ui: UI):
        self.token = token
        self.ui = ui
        self.last_headers = {}

    def request(self, method: str, path: str, body: dict | None = None):
        """Return (status, data). Retries rate limits (429) and network errors."""
        headers = {"Authorization": self.token, "User-Agent": USER_AGENT}
        payload = None
        if body is not None:
            payload = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        network_tries = 0
        while True:
            req = urllib.request.Request(API + path, data=payload, method=method, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    self.last_headers = resp.headers
                    raw = resp.read()
                    return resp.status, (json.loads(raw) if raw else None)
            except urllib.error.HTTPError as e:
                self.last_headers = e.headers
                raw = e.read()
                try:
                    data = json.loads(raw) if raw else None
                except ValueError:
                    data = None
                if e.code == 429:
                    wait = float((data or {}).get("retry_after", 5))
                    if wait > 2:
                        self.ui.warn(f"Discord asked to slow down, waiting {wait:.0f}s")
                    time.sleep(wait + 0.3)
                    continue
                if e.code == 401:
                    self.ui.fail("Discord rejected the token (401).", token_hint(self.token))
                return e.code, data
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                network_tries += 1
                if network_tries > 5:
                    return 0, {"message": f"network error: {getattr(e, 'reason', e)}"}
                self.ui.warn(f"Network error, retrying in {network_tries * 2}s")
                time.sleep(network_tries * 2)

    def pace(self, floor: float):
        """Sleep only as long as Discord's X-RateLimit headers require, never less than floor."""
        h = self.last_headers or {}
        try:
            remaining = int(h.get("X-RateLimit-Remaining", "1"))
            reset_after = float(h.get("X-RateLimit-Reset-After", "0"))
        except (TypeError, ValueError):
            remaining, reset_after = 1, 0.0
        if remaining <= 0:
            time.sleep(max(reset_after, floor) + 0.05)
        elif floor > 0:
            time.sleep(floor)

    def me(self):
        status, data = self.request("GET", "/users/@me")
        if status != 200:
            hint = token_hint(self.token) if status in (400, 403) else str(data)
            self.ui.fail(f"Could not load your account ({status}).", hint)
        return data

    def dm_channels(self):
        status, data = self.request("GET", "/users/@me/channels")
        if status != 200:
            self.ui.fail(f"Could not load your DMs ({status}).", str(data))
        return data

    def iter_messages(self, channel_id: str, before: int | None):
        """Yield every message, newest first."""
        cursor = before
        while True:
            q = {"limit": 100}
            if cursor:
                q["before"] = cursor
            status, batch = self.request(
                "GET", f"/channels/{channel_id}/messages?{urllib.parse.urlencode(q)}")
            if status != 200:
                self.ui.warn(f"Stopped reading messages: {error_reason(status, batch)}")
                return
            if not batch:
                return
            yield from batch
            cursor = batch[-1]["id"]

    def delete(self, channel_id: str, message_id: str):
        return self.request("DELETE", f"/channels/{channel_id}/messages/{message_id}")

    def open_dm(self, user_id: str):
        status, ch = self.request("POST", "/users/@me/channels", {"recipient_id": user_id})
        return ch if status == 200 else None

    def find_dm_by_user(self, channels: list, name: str):
        """Find a DM by username or display name; open it from the friends list if closed."""
        name = name.lower().lstrip("@")

        def same(u: dict) -> bool:
            return name in {(u.get("username") or "").lower(), (u.get("global_name") or "").lower()}

        for ch in channels:
            recips = ch.get("recipients", [])
            if ch.get("type") == 1 and recips and same(recips[0]):
                return ch
        status, rels = self.request("GET", "/users/@me/relationships")
        if status == 200:
            for rel in rels:
                if same(rel.get("user", {})):
                    return self.open_dm(rel["user"]["id"])
        return None

    def resolve(self, channels: list, text: str):
        """Turn a channel ID, user ID, DM link or username into a channel."""
        text = text.strip()
        link = LINK_RE.search(text)
        if link:
            text = link.group(1)
        if ID_RE.match(text):
            by_id = {c["id"]: c for c in channels}
            if text in by_id:
                return by_id[text]
            status, ch = self.request("GET", f"/channels/{text}")
            if status == 200:
                return ch
            return self.open_dm(text)  # maybe a user ID
        return self.find_dm_by_user(channels, text)


# ---------------------------------------------------------------- cleaning

def channel_label(ch: dict) -> str:
    if ch.get("name"):
        return f"Group · {ch['name']}"
    names = [r.get("username") or r.get("global_name") or "?" for r in ch.get("recipients", [])]
    return ("DM · @" + ", @".join(names)) if names else f"Channel {ch['id']}"


def list_dms(ui: UI, channels: list) -> dict:
    for i, ch in enumerate(channels, 1):
        ui.line(f"  {ui.paint(f'{i:>3}', ACCENT)}  {channel_label(ch)}  {ui.paint(ch['id'], MUTED)}")
    ui.line()
    return {str(i): ch for i, ch in enumerate(channels, 1)}


def ask_conversation(api: Discord, ui: UI, channels: list):
    ui.note("Paste a channel ID, a DM link, or the other person's username.")
    ui.note("Type 'list' to see your open DMs.")
    ui.line()
    numbered = {}
    while True:
        answer = ui.ask("Conversation: ")
        if not answer:
            continue
        if answer.lower() == "list":
            ui.line()
            numbered = list_dms(ui, channels)
            ui.note("Type a number from the list, or paste an ID or username.")
            continue
        if answer in numbered:
            return numbered[answer]
        ui.live("  " + ui.paint("Looking it up…", MUTED))
        ch = api.resolve(channels, answer)
        if ch:
            return ch
        ui.warn("Not found. Check the ID or username, or open the DM in Discord once.")


def in_filters(msg: dict, after_sf: int | None, contains: str | None) -> bool:
    if after_sf and int(msg["id"]) <= after_sf:
        return False
    if contains and contains.lower() not in (msg.get("content") or "").lower():
        return False
    return True


def scan(api: Discord, ui: UI, ch: dict, my_id: str, args) -> dict:
    """Sort messages into: yours (deletable), your system messages, theirs."""
    before_sf = snowflake_from_date(args.before) if args.before else None
    after_sf = snowflake_from_date(args.after) if args.after else None
    res = {"yours": [], "system": 0, "theirs": 0, "checked": 0}
    for msg in api.iter_messages(ch["id"], before_sf):
        if after_sf and int(msg["id"]) <= after_sf:
            break
        res["checked"] += 1
        if in_filters(msg, after_sf, args.contains):
            if msg["author"]["id"] != my_id:
                res["theirs"] += 1
            elif msg.get("type") in UNDELETABLE_TYPES:
                res["system"] += 1
            else:
                res["yours"].append(msg)
        if res["checked"] % 25 == 0:
            ui.live("  " + ui.paint("Scanning", ACCENT)
                    + ui.paint(f"  {res['checked']:,} read  ·  {len(res['yours']):,} yours", MUTED))
    return res


def delete_all(api: Discord, ui: UI, ch: dict, msgs: list, args, log: RunLog, label: str):
    """Delete msgs. Returns (deleted, to_retry, failure_reasons)."""
    ok, retry, reasons = 0, [], Counter()
    started = time.time()
    for i, msg in enumerate(msgs, 1):
        status, data = api.delete(ch["id"], msg["id"])
        stamp = ui.paint(msg_time(msg), MUTED)
        if status in (200, 204, 404):
            ok += 1
            log.write(f"{msg['id']}\ttype={msg.get('type')}\t{status} ok")
            if args.verbose:
                ui.line(f"  {ui.paint('✕', RED)}  {stamp}  {ui.preview(msg)}")
        else:
            reason = error_reason(status, data)
            log.write(f"{msg['id']}\ttype={msg.get('type')}\t{reason}")
            if status == 0 or status >= 500:
                retry.append(msg)  # temporary: try again later
            else:
                reasons[reason] += 1
                ui.line(f"  {ui.paint('!', YELLOW)}  {stamp}  {ui.paint(reason, YELLOW)}")
        ui.progress(label, i, len(msgs), started)
        if i < len(msgs):
            api.pace(args.delay)
    ui.keep_live()
    return ok, retry, reasons


def clean(api: Discord, ui: UI, ch: dict, my_id: str, args, log: RunLog, step_no: int) -> dict:
    ui.step(step_no, "Scan")
    ui.field("Chat", ui.paint(channel_label(ch), BOLD))
    log.write(f"# channel {ch['id']}")
    res = scan(api, ui, ch, my_id, args)
    found = res["yours"]
    log.write(f"# read={res['checked']} yours={len(found)} system={res['system']} theirs={res['theirs']}")

    ui.field("Read", f"{res['checked']:,} messages")
    if found:
        ui.field("Range", f"{msg_time(found[-1])[:10]} → {msg_time(found[0])[:10]}")
    ui.line()
    ui.tree([
        ("Yours", len(found), "will be deleted", ACCENT),
        ("Your calls", res["system"], "call/system messages; Discord blocks deleting these", YELLOW),
        ("Theirs", res["theirs"], "only the other person can delete these", MUTED),
    ])
    out = {"deleted": 0, "failed": Counter()}
    if not found:
        ui.line()
        ui.ok("Nothing of yours left to delete here.")
        return out

    if args.dry_run:
        ui.line()
        for msg in found[:12]:
            ui.line(f"  {ui.paint(msg_time(msg), MUTED)}  {ui.preview(msg)}")
        if len(found) > 12:
            ui.note(f"… and {len(found) - 12:,} more")
        out["deleted"] = len(found)
        return out

    ui.step(step_no + 1, "Delete")
    if not args.yes:
        ui.warn(f"This permanently deletes {len(found):,} messages. It cannot be undone.")
        answer = ui.ask(f"Type {ui.paint('DELETE', RED, BOLD)} to start: ")
        if answer.lower() not in ("delete", "yes", "حذف"):
            ui.note("Cancelled. Nothing was deleted.")
            return out
        ui.line()

    ok, retry, reasons = delete_all(api, ui, ch, found, args, log, "Deleting")
    if retry:
        ui.note(f"Retrying {len(retry):,} messages that hit a temporary error")
        time.sleep(3)
        ok2, retry2, reasons2 = delete_all(api, ui, ch, retry, args, log, "Retrying")
        ok += ok2
        reasons.update(reasons2)
        if retry2:
            reasons["temporary error (server/network)"] += len(retry2)
    ui.ok(f"Deleted {ok:,} of {len(found):,} messages")
    out["deleted"], out["failed"] = ok, reasons
    return out


def summary(ui: UI, args, totals: dict, started: float, stopped: bool, log: RunLog):
    failed = sum(totals["failed"].values())
    if stopped:
        title, color = "STOPPED", YELLOW
    elif args.dry_run:
        title, color = "DRY RUN COMPLETE", ACCENT
    elif failed:
        title, color = "DONE WITH ERRORS", YELLOW
    else:
        title, color = "DONE", GREEN

    def row(label, value, vcolor=None):
        styled = ui.paint(f"{label:<13}", MUTED) + ui.paint(value, BOLD, *([vcolor] if vcolor else []))
        return f"{label:<13}{value}", styled

    rows = [("", ""), (title, ui.paint(title, BOLD, color)), ("", "")]
    rows.append(row("Would delete" if args.dry_run else "Deleted", f"{totals['deleted']:,}"))
    if failed:
        rows.append(row("Failed", f"{failed:,}", RED))
    rows += [row("Time", fmt_duration(time.time() - started)), ("", "")]
    ui.line()
    ui.box(rows, color)
    if failed:
        ui.line()
        ui.line("  " + ui.paint("Why some failed", BOLD))
        for reason, n in totals["failed"].most_common(6):
            ui.line(f"  {ui.paint(f'{n:>6,}', RED)}  {reason}")
    ui.line()
    ui.note(f"Log: {log.path}")
    ui.line()


# ---------------------------------------------------------------- main

def parse_args():
    p = argparse.ArgumentParser(
        prog="vanish", description="Delete your own messages from Discord DMs.")
    p.add_argument("--user", help="username of the other person in the DM")
    p.add_argument("--channel", action="append", help="channel ID or DM link (repeatable)")
    p.add_argument("--all", action="store_true", help="every open DM")
    p.add_argument("--before", type=parse_date, help="only messages before YYYY-MM-DD")
    p.add_argument("--after", type=parse_date, help="only messages after YYYY-MM-DD")
    p.add_argument("--contains", help="only messages containing this text")
    p.add_argument("--delay", type=float, default=0.25,
                   help="minimum seconds between deletes (default 0.25); "
                        "Discord's rate-limit headers set the real pace")
    p.add_argument("--verbose", action="store_true", help="print every deleted message")
    p.add_argument("--dry-run", action="store_true", help="show what would be deleted, delete nothing")
    p.add_argument("--yes", action="store_true", help="skip the confirmation prompt")
    p.add_argument("--version", action="version", version=f"Vanish {VERSION}")
    return p.parse_args()


def run(args, ui: UI, totals: dict, log: RunLog):
    # Step 1: sign in
    ui.step(1, "Sign in")
    token = os.environ.get("DISCORD_TOKEN") or ui.secret("Discord token (hidden): ")
    token = clean_token(token)
    if not token:
        ui.fail("No token entered.")
    api = Discord(token, ui)
    ui.live("  " + ui.paint("Signing in…", MUTED))
    me = api.me()
    channels = api.dm_channels()
    ui.ok("Signed in as " + ui.paint(me.get("global_name") or me["username"], BOLD)
          + ui.paint(f"  @{me['username']}  ·  {len(channels)} open DMs", MUTED))
    if args.dry_run:
        ui.note("Dry run: nothing will be deleted.")

    def tally(out):
        totals["deleted"] += out["deleted"]
        totals["failed"].update(out["failed"])

    # Fixed targets from the command line
    targets = []
    if args.user:
        ch = api.find_dm_by_user(channels, args.user)
        if not ch:
            ui.fail(f"No DM found with @{args.user}.", "Open the DM in Discord once, then try again.")
        targets = [ch]
    elif args.channel:
        for item in args.channel:
            ch = api.resolve(channels, item)
            if not ch:
                ui.fail(f"Channel not found: {item}")
            targets.append(ch)
    elif args.all:
        targets = channels
    if targets:
        for ch in targets:
            tally(clean(api, ui, ch, me["id"], args, log, 2))
        return

    # Interactive: ask for a conversation, clean it, offer another
    while True:
        ui.step(2, "Choose a conversation")
        ch = ask_conversation(api, ui, channels)
        tally(clean(api, ui, ch, me["id"], args, log, 3))
        ui.line()
        if ui.ask("Clean another conversation? (y/N): ").lower() not in ("y", "yes"):
            return


def main():
    args = parse_args()
    ui = UI()
    ui.header()
    log = RunLog()
    totals = {"deleted": 0, "failed": Counter()}
    started = time.time()
    stopped = False
    try:
        run(args, ui, totals, log)
    except KeyboardInterrupt:
        stopped = True
    finally:
        log.write(f"# done deleted={totals['deleted']} failed={dict(totals['failed'])}")
        log.close()
    summary(ui, args, totals, started, stopped, log)


if __name__ == "__main__":
    main()
