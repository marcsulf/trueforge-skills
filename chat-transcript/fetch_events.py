#!/usr/bin/env python3
"""Fetch a TrueForge chat session's event log (with exact timestamps).

Usage:
  python3 fetch_events.py <session-url-or-id> [output-file]

Examples:
  python3 fetch_events.py http://einstein.whitmore4792:8790/sessions/01m9k8...
  python3 fetch_events.py 01m9k8wfvsyqse6kzys5jc48aj events.json

Defaults: base URL http://einstein.whitmore4792:8790, output events.json.
If the API ever starts requiring auth, set env vars TF_BASE_URL, TF_COOKIE,
or TF_TOKEN instead of editing the script.
"""
import json, os, re, sys, urllib.request

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    arg = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else 'events.json'

    # Accept a full session URL or a bare session id
    m = re.search(r'/sessions/([a-z0-9]+)', arg)
    session_id = m.group(1) if m else arg.strip()

    base = os.environ.get('TF_BASE_URL', 'http://einstein.whitmore4792:8790').rstrip('/')
    url = f'{base}/api/v1/sessions/{session_id}/events'

    req = urllib.request.Request(url, headers={'Accept': 'application/json'})
    if os.environ.get('TF_COOKIE'):
        req.add_header('Cookie', os.environ['TF_COOKIE'])
    if os.environ.get('TF_TOKEN'):
        req.add_header('Authorization', f'Bearer {os.environ["TF_TOKEN"]}')

    last_err = None
    for attempt in range(1, 4):
        try:
            print(f'Fetching {url} (attempt {attempt}/3, timeout 120s)...')
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read())
            break
        except Exception as e:
            last_err = e
            if attempt < 3:
                print(f'  attempt {attempt} failed: {e} — retrying in 3s...')
                import time; time.sleep(3)
    else:
        sys.exit(f'FAILED to fetch {url} after 3 attempts\n  {last_err}\n  Tips: check the base URL (TF_BASE_URL), that you are on the right network, and that the server is responsive (open the session in your browser).')

    n = len(data.get('data', []))
    with open(out, 'w') as f:
        json.dump(data, f)
    print(f'OK: saved {n} events to {out} ({os.path.getsize(out):,} bytes)')
    print('Now drag-and-drop that file into the chat and ask for your transcript.')

if __name__ == '__main__':
    main()
