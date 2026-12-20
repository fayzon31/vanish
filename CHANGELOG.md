# Changelog

## 1.0.0

First release.

- One-click launcher: double-click `start.bat`.
- Runs locally; talks only to Discord's official API, no tracking.

- Guided three-step flow: token, conversation, confirm.
- Accepts a channel ID, user ID, DM link or username, or a choice from a list.
- Scans first and shows your messages, your call messages and the other person's messages.
- Paces deletes by Discord's rate-limit headers; retries temporary errors.
- Filters by date and text; dry-run mode.
- Diagnostic log with message IDs and error codes only.
