# LaBDF plugins for Claude Code

Claude Code tools for long unattended runs: a free quota status line, a free report of where your quota went, a free guard against hidden Claude calls, and a paid kit with the full guard that blocks hidden headless Claude calls and destructive commands.

Paid kit: 9 € ([jump to it](#quota-saver-kit-paid-9-))

![Quota bar in the Claude Code status line: 42 %, then ! at 84 %, then STOP at 96 %](images/quota-saver-1.png)

## quota-audit (free)
Where did my quota go? Reads the session logs already on your computer and shows what weighed most: long conversations,
big results, images, files read twice. Offline and read-only; the figures are estimates.

```
/plugin marketplace add LaBDF/claude-plugins
/plugin install quota-audit@labdf
```
Restart Claude Code, then type `/quota-audit:quota-audit`. Needs Python 3; tested on Windows only so far. [Example report and details](plugins/quota-audit/README.md)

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

## guard-lite (free)
A hook that refuses hidden Claude calls: a tool command that runs the Claude CLI in print mode spends your
quota without showing up in your chat. guard-lite blocks it and tells Claude why.

```
/plugin marketplace add LaBDF/claude-plugins
/plugin install guard-lite@labdf
```
Restart Claude Code. Needs Python 3. Allow one call on purpose with `QSK_LLM_OK=1` in the command.

## Quota Saver Kit (paid, 9 €)
For people who leave Claude Code working for hours. Everything in quota-bar and guard-lite, plus:

- **the full guard before every command:** besides hidden Claude calls, it blocks `rm -rf ~` and drive roots, force pushes to main, `git reset --hard` in repos you protect, and killing programs you protect by name (your game, your editor), and lets normal commands through;
- **autosave** of every Claude turn as a local git commit, in the projects you choose;
- a free local model (Ollama) that can read big logs and files for Claude;
- a screenshot shrinker (Windows);
- quota rules for your CLAUDE.md and an overnight-run template;
- a guided installer, an uninstaller and 244 automated tests.

No promised saving: run quota-audit first to see what weighs in your own usage. The guard is not a security sandbox.

![The guard blocks rm -rf, a hidden claude -p call and taskkill on a protected game, and allows git status](images/quota-saver-2.png)

![The installer in dry-run mode lists every file it will write before it writes anything](images/quota-saver-3.png)

**Get it:** https://buy.polar.sh/polar_cl_7SDK55XG4GodfteoQVUXcdM0Xse8rGWFHQcT20SNmuJ
If the kit doesn't work on your setup and I can't fix it, you get a full refund within 14 days.

quota-bar, quota-audit and guard-lite: MIT license (see LICENSE). Quota Saver Kit: proprietary license (use on your own machines, personal or commercial; no resale or sharing), see LICENSE.txt in the zip. Independent project, not made or endorsed by Anthropic.
