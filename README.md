# TrueForge Skills

Custom skills for TrueForge agents.

## Skills

### chat-transcript
Export a clean Markdown transcript of a chat session with exact timestamps.

- `chat-transcript/SKILL.md` - skill definition
- `chat-transcript/fetch_events.py` - user-run script to download the session event log
- `chat-transcript/scripts/parse_trueforge_events.py` - parses the event log into a transcript
- `chat-transcript/scripts/parse_transcript.py` - generic JSON fallback parser

Install: add this repo (path `chat-transcript`, ref `main`) to your TrueForge agent's skill configuration.
