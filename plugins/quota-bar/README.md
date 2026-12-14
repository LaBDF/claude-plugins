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

## Want more than a bar?
quota-bar only shows your quota. The paid **Quota Saver Kit** (9 EUR, one-time) adds what it takes to spend less
of it and to leave Claude running unattended:
- a guard that blocks hidden quota spend (`claude -p` started by a tool), `rm -rf ~`, and force pushes to main;
- a free local model (Ollama) that reads big logs so Claude does not;
- autosave of every turn as a local git commit, an overnight-run template, and 89 tests you can run yourself.

Details and refund policy: https://buy.polar.sh/polar_cl_FN2zFL5KhuKcJdfygQgS253h2OkZ3CrQPM8Xi3O8ERv
(Same author; the bar stays free and MIT.)

MIT license. Independent project, not made or endorsed by Anthropic.
