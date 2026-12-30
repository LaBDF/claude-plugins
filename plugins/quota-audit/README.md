# quota-audit (free)

Where did my Claude Code quota go? One command reads the session logs already on your computer and shows what weighed
most: re-reading a long conversation, big tool results, images, or the same file read twice.

## Example
Part of a real report (one PC, 30 days):

```
   55.9 %  reading the same conversation again at every request
   25.8 %  new content entering the conversation
   18.0 %  what Claude writes
    0.3 %  other input

Tool results caused about 11.4 % of the total. Inside that:
    1.0 %  235 big text results (over 5000 tokens each)
    0.6 %  522 results with images
    0.0 %  4 files read again, unchanged

What to do first:
  - Long conversations cost you most: use /clear when you change topic. Free, no tool needed.
```
Your shares may be very different.

## Install
```
/plugin marketplace add LaBDF/claude-plugins
/plugin install quota-audit@labdf
```
Restart Claude Code, then type `/quota-audit:quota-audit` (or `/quota-audit:quota-audit 30` for 30 days). Needs Python 3.
Tested on Windows only so far; if it breaks on macOS or Linux, please open an issue.

Without the plugin: download `audit.py` and run `python audit.py`. It is one file with no dependencies.

```
python audit.py --days 30             another period
python audit.py --split 2026-12-14    before and after a day, for example when you installed a tool
python audit.py --share               short version without tool or file names, to post in public
python audit.py --json                raw figures
```

## Privacy
The script is offline and read-only: it sends nothing and writes nothing. It prints tool names, file names (without their
folder) and sizes, never your messages. To post a result in public, run the script yourself with `python audit.py --share`: it prints percentages, the period and a rounded number of sessions, with no tool, file or project names. The slash command `/quota-audit:quota-audit` does **not** use `--share`: its report contains tool and file names, so do not paste it in public. Claude reads the report like any other command output.

## Limits
Every figure is an estimate. Anthropic does not publish how the subscription quota is counted, so read the shares, not
the absolute numbers. Logs that Claude Code already deleted are not counted.

## Tests
```
python -I tests/test_audit.py
```

MIT license. Independent project, not made or endorsed by Anthropic.
