---
name: chat-transcript
description: Export a clean, human-readable Markdown transcript of the current chat session — just the user and assistant turns, in order, with timestamps, excluding all tool calls, tool results, and sub-agent internal work. Use this whenever the user asks to "export the transcript", "save this conversation", "give me a record of our chat", "write up our session", "chat log", or anything similar, even if they phrase it casually like "can I have a copy of what we talked about?"
---

# Chat Transcript

Produce a single Markdown file capturing the conversation between the user and
the assistant, turn by turn. The transcript is for human reading, so it should
be clean and continuous — the reader sees a natural dialogue, not an agent's
internal machinery.

## What to include

- **User turns**: exactly what the user said, verbatim.
- **Assistant turns**: the assistant's visible replies to the user (the text
  actually shown in the chat), lightly cleaned: keep formatting (lists, tables,
  code blocks) but drop anything that was scaffolding (e.g., "let me check
  that" filler that was immediately superseded may be trimmed only if the
  platform exposes separate draft/visible messages — otherwise keep verbatim).
- **Turn order**: strictly chronological, alternating as in the real session.

## What to exclude

- Tool calls, tool names, tool inputs, and tool outputs.
- Sub-agent sessions: the delegation request and the sub-agent's work are
  internal. However, if the assistant summarized sub-agent findings in a
  visible reply, that visible reply IS included (it's part of the dialogue).
- System prompts, internal tags, environment details, and credentials.
  Never include anything the user could not see in their own chat UI, and
  never include secrets from environment variables.

## Timestamps

Exact per-message timestamps live in TrueForge's backend (rendered by the UI
in `HH:MM:SS AM/PM`) but are NOT exposed to the agent. Get them via the best
available source, in this order:

1. **TrueForge event log (preferred)**: exact timestamps live in the session
   event log, served by `GET /api/v1/sessions/{id}/events`. Preferred way to
   obtain it: the user runs the bundled `fetch_events.py` script on their own
   machine (it needs network access to the TrueForge server, which the agent
   sandbox does not have): `python3 fetch_events.py <session-url-or-id>` →
   produces `events.json` → user drags it into the chat. If the script is not
   available, fall back to the browser method: F12 → Network tab → filter for
   `events` → right-click the entry → Copy → "Copy response" → save as
   `events.json` and upload.
   Parse it with the bundled script:
   `python3 scripts/parse_trueforge_events.py events.json`
   Known quirks handled by the script: events arrive newest-first (reverse
   them); user text may be stored as single-character chunks (rejoin when all
   fragments are <= 2 chars); tool/sub-agent events are skipped automatically.

2. **Proactive ask**: if the user did not mention timestamps and you have no
   file, ASK for one before generating the transcript — scrolling the whole
   chat for times is exactly what they want to avoid. Offer: "Paste or upload
   your messages export and I'll extract exact times automatically; otherwise
   I'll use estimates."

3. **Proportional estimation (last resort)**: anchor session start and "now"
   (via `get_current_datetime`), distribute intermediate turns proportionally,
   mark them `~`. Never present estimates with false precision.

Format timestamps as **full date + time in the user's local timezone**
(`YYYY-MM-DD HH:MM:SS AM/PM MST`, e.g. `2026-12-11 12:22:08 PM MST`) so
multi-day sessions read correctly. The parser defaults to America/Boise
(override via `TF_TZ` env var). Always keep the timezone abbreviation
explicit; never render timestamps as bare UTC or time-only.

## Output format

ALWAYS use this exact template:

```markdown
# Chat Transcript — [Session topic, short]

- **Date:** YYYY-MM-DD
- **Participants:** [user] and Assistant

---

## [User] — YYYY-MM-DD HH:MM:SS AM/PM TZ

[user's message, verbatim]

## [Assistant] — YYYY-MM-DD HH:MM:SS AM/PM TZ

[assistant's visible reply]

---
```

Repeat the turn block for every exchange, separated by `---`.

## Bundled resources

- `fetch_events.py` — run by the USER on their machine to download the
  session event log (`events.json`). The agent sandbox cannot reach the
  TrueForge server, so the user must run this themselves. Use `--slim` for
  large sessions (strips base64 attachment blobs; identical transcript output).
- `scripts/parse_trueforge_events.py` — parses a TrueForge `/events` export
  into a full Markdown transcript with exact local-timezone timestamps.
  Preferred path.
- `scripts/parse_transcript.py` — generic fallback for other JSON message
  exports (flexible field names, ISO or epoch-ms times).

## Delivery

1. Write the file to the sandbox (e.g., `/tmp/chat-transcript.md` or a
   user-requested filename like `transcript-2026-12-11.md`).
2. Verify the file contains no excluded content (re-scan it for tool names,
   internal tags, secrets) before delivering.
3. Deliver it as a downloadable artifact with a clear label, e.g.
   `[Chat transcript](/path/to/file.md)`.

## Edge cases

- **Very long sessions**: transcript everything; do not summarize unless the
  user explicitly asks for a summary instead.
- **Files the user shared**: reference them by name in the turn, but do not
  reproduce their contents in full inside the transcript unless they were
  central to the conversation.
- **User asks for partial transcript** ("just from when we discussed X"):
  honor the range, but say where it starts so it isn't mistaken for the whole
  session.
