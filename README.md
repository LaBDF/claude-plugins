# LaBDF plugins for Claude Code

## quota-bar (free)
Your Claude Code quota, always visible in the status line:

```
Opus | ctx 41% | 5h 62% | 7d 30%
```

It turns to `!` at 80 % and `STOP` at 95 %, so you can save your work before you hit the limit.

### Install
```
/plugin marketplace add LaBDF/claude-plugins
/plugin install quota-bar@labdf
/quota-bar:setup-statusline
```
Restart Claude Code. Needs Python 3. Thresholds: env vars `QSK_WARN` and `QSK_STOP` (default 80 and 95).

### Uninstall
`/plugin uninstall quota-bar@labdf`, then remove the `statusLine` entry from `~/.claude/settings.json`.

## Quota Saver Kit (paid, 9 €)
Everything in quota-bar, plus:
- a free local model (Ollama) that reads big logs and files so Claude doesn't spend quota on them;
- a screenshot shrinker (Windows);
- a guard against hidden quota spend and destructive commands;
- autosave of every Claude turn as a local git commit;
- quota rules for your CLAUDE.md and an overnight-run template;
- a guided installer, an uninstaller and 89 automated tests.

**Get it:** https://buy.polar.sh/polar_cl_FN2zFL5KhuKcJdfygQgS253h2OkZ3CrQPM8Xi3O8ERv
If the kit doesn't work on your setup and I can't fix it, you get a full refund within 14 days.

MIT license. Independent project, not made or endorsed by Anthropic.
