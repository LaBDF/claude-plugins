# Claude Code status line: model | context % | 5-hour and 7-day quota (warning at 80 %, STOP at 95 %) | cost.
# Wire it in ~/.claude/settings.json:  "statusLine": {"type": "command", "command": "python -I <kit>/statusline.py"}
# Thresholds can be changed with env vars QSK_WARN and QSK_STOP.
import json
import os
import sys

WARN = float(os.environ.get("QSK_WARN", 80))
STOP = float(os.environ.get("QSK_STOP", 95))


def build(d):
    def g(*path):
        v = d
        for p in path:
            if not isinstance(v, dict):
                return None
            v = v.get(p)
        return v

    parts = [g("model", "display_name") or "Claude"]
    ctx = g("context_window", "used_percentage")
    if isinstance(ctx, (int, float)):
        parts.append(f"ctx {ctx:.0f}%")
    for name, key in (("5h", "five_hour"), ("7d", "seven_day")):
        pct = g("rate_limits", key, "used_percentage")
        if isinstance(pct, (int, float)):
            flag = " STOP" if pct >= STOP else (" !" if pct >= WARN else "")
            parts.append(f"{name} {pct:.0f}%{flag}")
    cost = g("cost", "total_cost_usd")
    if isinstance(cost, (int, float)) and cost > 0:
        parts.append(f"${cost:.2f}")
    return " | ".join(parts)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        print(build(json.loads(sys.stdin.buffer.read())))
    except Exception:
        print("Claude")
