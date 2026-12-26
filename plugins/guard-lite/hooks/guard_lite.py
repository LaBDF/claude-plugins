"""guard-lite: a PreToolUse hook that stops Claude Code from starting a hidden Claude call.

When a Bash or PowerShell command runs the Claude CLI in print mode (`claude -p ...`, `claude --print`,
also behind npx/env/sudo, inside `bash -c` or `$( )`), that call spends your quota without showing up in your chat. guard-lite refuses
it and tells Claude why. Add QSK_LLM_OK=1 to the command to allow one call on purpose.

Fails open: if anything goes wrong here, the command is allowed. MIT license, LaBDF.
"""
import json
import re
import sys

LAUNCHERS = {"npx", "bunx", "pnpx", "dlx", "exec", "env", "sudo", "&", "call", "start", "pnpm", "yarn"}
CLI_NAMES = {"claude", "claude.exe", "claude-code", "claude.cmd", "claude.ps1"}
WRAPPERS = {"sudo", "doas", "env", "command", "exec", "nohup", "time", "nice", "start", "call", "&"}
OPENERS = {"(", "{", "!", "then", "do", "else", "if", "while", "&", "."}
REASON = ("guard-lite: this command starts the Claude CLI in print mode, a hidden Claude call that spends the "
          "user's quota without them seeing it. Do the work yourself in this session, or ask the user; only after "
          "they say yes, add QSK_LLM_OK=1 to the command.")


def split_words(cmd):
    """Simple commands of one line of shell, as (list of words without quotes). None if a quote stays open."""
    out, words, word, quote, i = [], [], None, "", 0

    def end_word():
        nonlocal word
        if word is not None:
            words.append(word)
        word = None

    def end_command():
        nonlocal words
        end_word()
        if words:
            out.append(words)
        words = []

    while i < len(cmd):
        c, after = cmd[i], cmd[i + 1:i + 2]
        if quote:
            if c == "\\" and after == '"' and quote == '"' and cmd[i + 2:i + 3].strip():
                word += '"'  # \" inside a string; "C:\" followed by a space or the end closes it
                i += 1
            elif c == quote:
                quote = ""
            else:
                word += c
        elif c in "\"'":
            quote, word = c, word or ""
        elif c in "\r\n;|" or (c == "&" and after != ">" and cmd[i - 1:i] not in (">", "<") and (words or word)):
            end_command()
        elif c in " \t":
            end_word()
        elif c == "#" and word is None:
            while i < len(cmd) and cmd[i] != "\n":
                i += 1
            continue
        elif c in "()" and not (c == "(" and (word or "").endswith("$")) and "$(" not in (word or ""):
            end_command()
        else:
            word = (word or "") + c
        i += 1
    end_command()
    return None if quote else out


def segments(cmd, depth=0):
    """Every simple command in a command line, also inside $( ), `bash -c "..."`, `cmd /c`, `powershell -Command`."""
    cmd = re.sub(r"`\r?\n", " ", cmd)  # PowerShell line continuation
    # text written to a file with cat <<'EOF' is not run
    cmd = re.sub(r"(?m)^(\s*(?:cat|tee)\b[^\n|;&]*<<-?\s*(['\"])(\w+)\2[^\n|;&]*)\n(?:.*\n)*?\s*\3[ \t]*$", r"\1", cmd)
    found = split_words(cmd)
    if found is None:  # open quote (an apostrophe in a text): plain split, better than nothing
        found = [[t.strip("\"'") for t in seg.split()] for seg in re.split(r"\|\|?|&&|;|\r?\n", cmd)]
    for toks in found:
        while toks and (toks[0] in OPENERS or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=(?!\$\()", toks[0])):  # VAR=1 cmd
            toks = toks[1:]
        if not toks:
            continue
        yield toks
        inner = toks
        while inner and prog(inner[0]) in WRAPPERS:  # sudo -u root cmd, env A=1 cmd
            inner = inner[1:]
            while inner and (inner[0].startswith("-") or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", inner[0])):
                inner = inner[2 if inner[0] in ("-u", "-g") else 1:]
        if inner and inner is not toks:
            yield inner
        if depth < 4 and inner:
            name, sub = re.sub(r"\.exe$", "", prog(inner[0])), ""
            for i, a in enumerate(inner[1:], 1):
                if name in ("bash", "sh", "zsh", "dash") and re.match(r"^-[a-z]*c$", a):
                    sub = " ".join(inner[i + 1:i + 2])
                elif name == "eval":
                    sub = " ".join(inner[1:])
                elif (name == "cmd" and a.lower() in ("/c", "/k")) or (
                        name in ("powershell", "pwsh") and re.match(r"^-c(ommand)?$", a, re.I)):
                    sub = " ".join(inner[i + 1:])
                if sub:
                    yield from segments(sub, depth + 1)
                    break
    if depth < 4:
        for sub in re.findall(r"\$\(([^()]*)\)", re.sub(r"'[^']*'", "''", cmd)):
            yield from segments(sub, depth + 1)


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
    data = json.loads(sys.stdin.buffer.read())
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
