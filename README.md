# LaBDF plugins for Claude Code

Two Claude Code tools for long unattended runs: a free quota status line, and a paid guard that blocks hidden headless Claude calls and destructive commands.

Paid kit: 9 € ([jump to it](#quota-saver-kit-paid-9-))

![Quota bar in the Claude Code status line: 42 %, then ! at 84 %, then STOP at 96 %](images/quota-saver-1.png)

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
For people who leave Claude Code working for hours. Everything in quota-bar, plus:

- **a guard before every command:** it blocks hidden `claude -p` calls that spend quota in the background, `rm -rf ~`, and killing processes you protect, and lets normal commands through;
- **a free local model** (Ollama) that reads big logs and files so Claude doesn't spend quota on them;
- a screenshot shrinker (Windows);
- autosave of every Claude turn as a local git commit;
- quota rules for your CLAUDE.md and an overnight-run template;
- a guided installer, an uninstaller and 89 automated tests.

![The guard blocks rm -rf, a hidden claude -p call and taskkill on a protected game, and allows git status](images/quota-saver-2.png)

![The installer in dry-run mode lists every file it will write before it writes anything](images/quota-saver-3.png)

**Get it:** https://buy.polar.sh/polar_cl_7SDK55XG4GodfteoQVUXcdM0Xse8rGWFHQcT20SNmuJ
If the kit doesn't work on your setup and I can't fix it, you get a full refund within 14 days.

quota-bar: MIT license (see LICENSE). Quota Saver Kit: proprietary license (use on your own machines, personal or commercial; no resale or sharing), see LICENSE.txt in the zip. Independent project, not made or endorsed by Anthropic.
