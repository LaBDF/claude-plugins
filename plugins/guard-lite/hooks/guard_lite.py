"""guard-lite: a PreToolUse hook that stops Claude Code from starting a hidden Claude call.

When a Bash or PowerShell command runs the Claude CLI in print mode (`claude -p ...`, `claude --print`,
also behind npx/env/sudo), that call spends your quota without showing up in your chat. guard-lite refuses
it and tells Claude why. Add QSK_LLM_OK=1 to the command to allow one call on purpose.

Fails open: if anything goes wrong here, the command is allowed. MIT license, LaBDF.
"""
import json
import re
import sys

LAUNCHERS = {"npx", "bunx", "pnpx", "dlx", "exec", "env", "sudo", "&", "call", "start", "pnpm", "yarn"}
CLI_NAMES = {"claude", "claude.exe", "claude-code", "claude.cmd", "claude.ps1"}
REASON = ("guard-lite: this command starts the Claude CLI in print mode, a hidden Claude call that spends the "
          "user's quota without them seeing it. Do the work yourself in this session, or ask the user; only after "
          "they say yes, add QSK_LLM_OK=1 to the command.")


def segments(cmd):
    """Split a command line into simple commands, each a list of tokens without quotes."""
    for seg in re.split(r"\|\|?|&&|;|\r?\n", cmd):
        toks = [t[1:-1] if len(t) > 1 and t[0] == t[-1] and t[0] in "\"'" else t
                for t in re.findall(r'"[^"]*"|\'[^\']*\'|\S+', seg)]
        while toks and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", toks[0]):  # VAR=1 cmd
            toks.pop(0)
        if toks:
            yield toks


def prog(tok):
    return re.split(r"[/\\]", tok)[-1].lower()


def llm_call(toks):
    i = 0
    while i < len(toks) - 1 and (prog(toks[i]) in LAUNCHERS or toks[i].startswith("-") or
                                 re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", toks[i])):  # env A=1 claude
        i += 1
    if prog(toks[i]) not in CLI_NAMES:
        return False
    return any(t in ("-p", "--print") or t.startswith("--print=") for t in toks[i + 1:])


def check(cmd):
    """Return a deny reason, or None to allow."""
    if not cmd or "QSK_LLM_OK=1" in cmd:
        return None
    return REASON if any(llm_call(s) for s in segments(cmd)) else None


def main():
    data = json.load(sys.stdin)
    reason = check((data.get("tool_input") or {}).get("command") or "")
    if reason:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                 "permissionDecision": "deny",
                                                 "permissionDecisionReason": reason}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # fail open
