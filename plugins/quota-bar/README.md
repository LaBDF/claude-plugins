# quota-bar (free)

Your Claude Code quota, always visible: `Opus | ctx 41% | 5h 62% | 7d 30%`. Turns to `!` at 80 % and `STOP` at 95 %.

## Install
```
/plugin marketplace add LaBDF/claude-plugins
/plugin install quota-bar@labdf
/quota-bar:setup-statusline
```
Restart Claude Code. Needs Python 3.

Thresholds: env vars `QSK_WARN` and `QSK_STOP` (default 80 and 95).

## Want to spend less quota, not just see it?
**Quota Saver** (paid) adds: a free local model that reads big logs instead of Claude, a screenshot shrinker
(about a third fewer tokens per image), a guard against hidden quota spend and destructive commands, autosave of
every turn, and an overnight-run template. Coming soon: watch this repo (Watch > Custom > Releases) to get told.

MIT license. Independent project, not made or endorsed by Anthropic.
