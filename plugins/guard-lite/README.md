# guard-lite (free)

A Claude Code hook that stops hidden Claude calls.

When a tool command runs the Claude CLI in print mode (`claude -p "..."` or `claude --print`, also behind
`npx`, `env` or `sudo`, or inside `bash -c`), that call spends your quota and never shows up in your chat. guard-lite refuses the
command and tells Claude why, so it does the work in the session you can see, or asks you.

## Install
```
/plugin marketplace add LaBDF/claude-plugins
/plugin install guard-lite@labdf
```
Restart Claude Code. Needs Python 3 (`python3`, `python` or `py` on your PATH; without it the guard cannot run).

## Allow one call on purpose
Tell Claude to add `QSK_LLM_OK=1` to the command. guard-lite lets that command through.

## What it does not do
It only looks at Bash and PowerShell commands that start the Claude CLI in print mode. It does not block other
tools, scripts that call an API directly, or destructive commands. If the hook itself fails, the command is
allowed (it never blocks your work by mistake).

## Tests
```
python tests/test_guard_lite.py
```

MIT license. Independent project, not made or endorsed by Anthropic.
