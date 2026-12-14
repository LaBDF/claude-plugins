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

## Quota Saver (paid, coming soon)
A local model that reads big logs instead of Claude, a screenshot shrinker, a guard against hidden quota spend and
destructive commands, autosave of every turn, and an overnight-run template.

MIT license. Independent project, not made or endorsed by Anthropic.
