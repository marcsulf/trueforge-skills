#!/usr/bin/env python3
"""Parse a TrueForge session /events export into a Markdown transcript.

Usage: python3 parse_trueforge_events.py events.json > transcript.md

The file is the JSON body of GET /api/v1/sessions/{id}/events — an object with
a "data" list of {turn_id, event} items (newest-first). Extracts user turns
(from turn.created events) and assistant replies (from turn.done events) with
exact created_at timestamps. Skips tool/sub-agent events.

Timestamps render as full date + time in the local timezone (default
America/Boise, override with the TF_TZ env var) so multi-day sessions read
correctly.
"""
import json, sys, os
from datetime import datetime, timezone

try:
    from zoneinfo import ZoneInfo
    _TZ = ZoneInfo(os.environ.get('TF_TZ', 'America/Boise'))
except Exception:
    _TZ = None

def fmt(iso):
    dt = datetime.fromisoformat(iso.replace('Z', '+00:00'))
    if _TZ is not None:
        dt = dt.astimezone(_TZ)
    tz = dt.strftime('%Z')
    return dt.strftime('%Y-%m-%d %I:%M:%S %p').lstrip('0') + ' ' + tz

def main(path):
    d = json.load(open(path))
    events = list(reversed(d['data']))  # chronological
    turns, current = [], None
    for item in events:
        ev = item.get('event', {})
        t = ev.get('type')
        if t == 'turn.created':
            text, files = [], []
            for block in ev.get('input', []):
                if isinstance(block, str):
                    text.append(block); continue
                if block.get('type') == 'user.message':
                    parts = []
                    for c in block.get('content', []):
                        if isinstance(c, str): parts.append(c)
                        elif c.get('type') == 'text': parts.append(c['text'])
                        elif c.get('type') == 'file': files.append(c.get('name', 'attachment'))
                    # Some sessions store text as single-char chunks; rejoin those.
                    if parts and all(len(x) <= 2 for x in parts):
                        parts = [''.join(parts)]
                    text.extend(parts)
            current = {'user_time': ev.get('created_at'), 'text': '\n'.join(text), 'files': files}
        elif t == 'turn.done' and current is not None:
            st = ev.get('state', {}) or {}
            out = st.get('output', {})
            current['assistant'] = out.get('content', '') if isinstance(out, dict) else str(out)
            current['done_time'] = ev.get('created_at')
            turns.append(current); current = None

    print('# Chat Transcript — [Session topic, short]\n')
    print('- **Date:**', turns[0]['user_time'][:10] if turns else '?')
    tzname = _TZ.key if _TZ else 'UTC'
    print(f'- **Source:** TrueForge session event log — exact timestamps ({tzname})\n')
    for tn in turns:
        att = f" *(attachments: {', '.join(tn['files'])})*" if tn['files'] else ''
        print('---\n')
        print(f"## User — {fmt(tn['user_time'])}{att}\n")
        print(tn['text'], '\n')
        print(f"## Assistant — {fmt(tn['done_time'])}\n")
        print(tn.get('assistant', ''), '\n')

if __name__ == '__main__':
    main(sys.argv[1])
