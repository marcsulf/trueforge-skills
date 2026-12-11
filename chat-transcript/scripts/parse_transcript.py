#!/usr/bin/env python3
"""Parse a chat message export (JSON) into a Markdown transcript.

Usage: python3 parse_transcript.py messages.json > transcript.md

Accepts a JSON array (or an object with a 'messages' key) of objects.
Recognized fields (case-insensitive):
  - role/speaker/author/from: 'user' or 'assistant'
  - content/text/message/body: the message text
  - timestamp/time/created_at/date/sent_at: ISO or epoch-ms timestamps
Turns missing timestamps are marked 'time unknown'.
"""
import json, sys
from datetime import datetime, timezone

ROLE_KEYS = ("role", "speaker", "author", "from", "sender")
TEXT_KEYS = ("content", "text", "message", "body")
TIME_KEYS = ("timestamp", "time", "created_at", "createdAt", "date", "sent_at", "sentAt")

def pick(d, keys):
    for k in keys:
        if k in d and d[k] is not None:
            return d[k]
    return None

def fmt_time(v):
    if v is None:
        return "time unknown"
    if isinstance(v, (int, float)) or (isinstance(v, str) and v.isdigit()):
        return datetime.fromtimestamp(float(v) / (1000 if v > 1e11 else 1), tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    try:
        return datetime.fromisoformat(str(v).replace("Z", "+00:00")).strftime("%Y-%m-%d %H:%M:%S %Z")
    except ValueError:
        return str(v)

def main(path):
    data = json.load(open(path))
    msgs = data.get("messages") if isinstance(data, dict) else data
    if not isinstance(msgs, list):
        sys.exit("Could not find a list of messages in the file")
    print("# Chat Transcript — [Session topic, short]\n")
    for m in msgs:
        role = str(pick(m, ROLE_KEYS) or "?").lower()
        if role not in ("user", "assistant"):
            continue  # skip system/tool turns
        speaker = "User" if role == "user" else "Assistant"
        text = pick(m, TEXT_KEYS)
        if isinstance(text, list):  # some APIs send content blocks
            text = "\n".join(b.get("text", "") for b in text if isinstance(b, dict))
        print(f"\n---\n\n## {speaker} — {fmt_time(pick(m, TIME_KEYS))}\n\n{text}\n")

if __name__ == "__main__":
    main(sys.argv[1])
