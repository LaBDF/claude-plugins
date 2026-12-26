# quota-audit (free)

Where did my Claude Code quota go? One command reads the session logs already on your computer and shows what weighed
most: re-reading a long conversation, big tool results, images, or the same file read twice.

## Install
```
/plugin marketplace add LaBDF/claude-plugins
/plugin install quota-audit@labdf
```
Restart Claude Code, then type `/quota-audit:quota-audit` (or `/quota-audit:quota-audit 30` for 30 days). Needs Python 3.

Without the plugin: download `audit.py` and run `python audit.py`. It is one file with no dependencies.

```
python audit.py --days 30             another period
python audit.py --split 2026-12-14    before and after a day, for example when you installed a tool
python audit.py --json                raw figures
```

## Privacy
The script is offline and read-only: it sends nothing and writes nothing. It prints tool names, file names (without their
folder) and sizes, never your messages. Look at the file names before you post a report in public. When you use the
slash command, Claude reads the report like any other command output.

## Limits
Every figure is an estimate. Anthropic does not publish how the subscription quota is counted, so read the shares, not
the absolute numbers. Logs that Claude Code already deleted are not counted.

## Tests
```
python -I tests/test_audit.py
```

MIT license. Independent project, not made or endorsed by Anthropic.
