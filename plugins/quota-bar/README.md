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

More LaBDF tools for Claude Code: https://github.com/LaBDF/claude-plugins

MIT license. Independent project, not made or endorsed by Anthropic.
