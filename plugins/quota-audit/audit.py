"""Where did my Claude Code quota go?  Free, offline, read-only.

    python audit.py             last 7 days
    python audit.py --days 30   another period
    python audit.py --share     a short version with no tool or file names, safe to post
    python audit.py --json      raw figures
    python audit.py --split 2026-12-14   before / after that day (you installed or changed something)

Reads the session logs Claude Code keeps in ~/.claude/projects. Sends nothing, writes nothing, prints no
conversation text: only tool names, file names and sizes.
Every figure is an ESTIMATE in "input-token equivalents" (cache read 0.1, cache write 1.25 or 2, output 5).
Anthropic does not publish how the subscription quota is counted, so read the shares, not the absolute numbers.
"""
import argparse
import base64
import calendar
import hashlib
import json
import os
import struct
import sys
import time

VERSION = "1.1.0"
READ, OUT, W5M, W1H = 0.1, 5.0, 1.25, 2.0
BIG = 5000          # tokens: a tool result worth handing to a local model or a search
CHARS = 4           # rough characters per token


def image_size(b64):
    """(width, height) from the first bytes of a PNG or JPEG, else None."""
    try:
        raw = base64.b64decode(b64[:200000 - 200000 % 4])
    except (ValueError, TypeError):
        return None
    if raw[:8] == b"\x89PNG\r\n\x1a\n" and len(raw) >= 24:
        return struct.unpack(">II", raw[16:24])
    if raw[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(raw) and raw[i] == 0xFF:
            if raw[i + 1] in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", raw[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", raw[i + 2:i + 4])[0]
    return None


def measure(content):
    """(text tokens, image tokens, fingerprint) of a tool result."""
    blocks = [{"type": "text", "text": content}] if isinstance(content, str) else (content or [])
    text = img = 0
    h = hashlib.sha256()
    for b in blocks:
        if not isinstance(b, dict):
            continue
        if b.get("type") == "text":
            t = b.get("text") or ""
            text += len(t) // CHARS
            h.update(t.encode("utf-8", "replace"))
        elif b.get("type") == "image":
            data = (b.get("source") or {}).get("data") or ""
            size = image_size(data)
            img += min(size[0] * size[1] // 750, 4800) if size else 1500
            h.update(data.encode("ascii", "replace"))
    return text, img, h.hexdigest()


def label(name, args):
    """Tool and file name only: a command line or a full path could hold something private."""
    p = args.get("file_path") if isinstance(args, dict) else None
    text = f"{name} {os.path.basename(p.replace(chr(92), '/'))}" if isinstance(p, str) else str(name)
    # names come from the logs: no terminal codes or hidden characters, and a limited length
    return "".join(c if c.isprintable() else "?" for c in text)[:80]


def scan(lines, since=0.0, known=None, until=0.0):
    """Figures for one session log (an iterable of JSON lines).

    known: ids already counted in other files. A resumed or forked session copies its old messages."""
    known = set() if known is None else known
    seen, tools, results, reads = {}, {}, [], {}
    segment = 0
    counts = [0]                      # requests per segment; a compaction starts a new segment
    for line in lines:
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if not isinstance(d, dict):
            continue
        if d.get("type") == "system" and d.get("subtype") == "compact_boundary":
            segment += 1
            counts.append(0)
            continue
        m = d.get("message")
        if not isinstance(m, dict):
            continue
        if since and stamp(d.get("timestamp")) < since:
            continue
        if until and stamp(d.get("timestamp")) >= until:
            continue
        content = m.get("content")
        if d.get("type") == "assistant":
            u = m.get("usage")
            if isinstance(u, dict) and (m.get("id") in seen or m.get("id") not in known):
                if m.get("id") not in seen:
                    counts[segment] += 1
                seen[m.get("id")] = u          # one answer spans several lines: keep the last usage
            for b in content if isinstance(content, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    tools[b.get("id")] = (b.get("name") or "?", b.get("input") or {})
        elif d.get("type") == "user" and isinstance(content, list):
            for b in content:
                if not isinstance(b, dict) or b.get("type") != "tool_result":
                    continue
                if b.get("tool_use_id") in known:
                    continue
                known.add(b.get("tool_use_id"))
                name, args = tools.get(b.get("tool_use_id"), ("?", {}))
                text, img, sha = measure(b.get("content"))
                again = False
                if name == "Read":
                    key = (segment, args.get("file_path"), args.get("offset"), args.get("limit"))
                    again = reads.get(key) == sha
                    reads[key] = sha
                results.append(dict(what=label(name, args), tool=name, text=text, img=img, again=again,
                                    seg=segment, at=counts[segment]))
    known.update(seen)
    total = dict(input=0.0, write=0.0, read=0.0, output=0.0)
    w5 = w1 = 0
    for u in seen.values():
        c = u.get("cache_creation") if isinstance(u.get("cache_creation"), dict) else {}
        h1 = c.get("ephemeral_1h_input_tokens") or 0
        m5 = max((u.get("cache_creation_input_tokens") or 0) - h1, 0)
        w5, w1 = w5 + m5, w1 + h1
        total["input"] += u.get("input_tokens") or 0
        total["write"] += m5 * W5M + h1 * W1H
        total["read"] += (u.get("cache_read_input_tokens") or 0) * READ
        total["output"] += (u.get("output_tokens") or 0) * OUT
    w = (w5 * W5M + w1 * W1H) / (w5 + w1) if w5 + w1 else W5M
    for r in results:                 # written to the cache once, then read again by every later request
        later = max(counts[r["seg"]] - r["at"] - 1, 0)
        r["cost"] = (r["text"] + r["img"]) * (w + READ * later)
    return dict(total=total, requests=len(seen), results=results)


def stamp(s):
    try:
        return calendar.timegm(time.strptime(s[:19], "%Y-%m-%dT%H:%M:%S"))
    except (TypeError, ValueError):
        return 0.0


def summarise(scans):
    total = dict(input=0.0, write=0.0, read=0.0, output=0.0)
    res, requests = [], 0
    for s in scans:
        requests += s["requests"]
        res += s["results"]
        for k in total:
            total[k] += s["total"][k]
    everything = sum(total.values()) or 1.0

    def group(keep):
        g = [r for r in res if keep(r)]
        return dict(count=len(g), share=round(100 * sum(r["cost"] for r in g) / everything, 1))

    top = {}
    for r in res:
        t = top.setdefault(r["what"], [0, 0.0])
        t[0] += 1
        t[1] += r["cost"]
    return dict(
        sessions=sum(1 for s in scans if s["requests"]), requests=requests,
        per_request=round(sum(total.values()) / requests) if requests else 0,
        shares={k: round(100 * v / everything, 1) for k, v in total.items()},
        results=group(lambda r: True),
        # the three groups below never overlap
        repeated=group(lambda r: r["again"]),
        images=group(lambda r: r["img"] and not r["again"]),
        big=group(lambda r: r["text"] >= BIG and not r["img"] and not r["again"]),
        top=[dict(what=k, count=v[0], share=round(100 * v[1] / everything, 1))
             for k, v in sorted(top.items(), key=lambda x: -x[1][1])[:10]])


def report(s, days):
    if not s["requests"]:
        return f"No Claude Code activity found in the last {days} days."
    sh = s["shares"]
    out = [f"Claude Code, last {days} days: {s['sessions']} sessions, {s['requests']} requests",
           "Shares of your usage (estimates, see the top of this file)", "",
           f"  {sh['read']:5.1f} %  reading the same conversation again at every request",
           f"  {sh['write']:5.1f} %  new content entering the conversation",
           f"  {sh['output']:5.1f} %  what Claude writes",
           f"  {sh['input']:5.1f} %  other input", "",
           f"Tool results caused about {s['results']['share']} % of the total. Inside that:",
           f"  {s['big']['share']:5.1f} %  {s['big']['count']} big text results (over {BIG} tokens each)",
           f"  {s['images']['share']:5.1f} %  {s['images']['count']} results with images",
           f"  {s['repeated']['share']:5.1f} %  {s['repeated']['count']} files read again, unchanged", "", "Heaviest:"]
    out += [f"  {t['share']:5.1f} %  {t['what']} (x{t['count']})" for t in s["top"]]
    tips = []
    if sh["read"] >= 40:
        tips.append("Long conversations cost you most: use /clear when you change topic. Free, no tool needed.")
    if s["big"]["share"] >= 5:
        tips.append("Big results: ask for a search or a line range, or let a local model read the file.")
    if s["images"]["share"] >= 5:
        tips.append("Images: use smaller screenshots, or ask for the page text.")
    if s["repeated"]["share"] >= 2:
        tips.append("Repeated reads: tell Claude in CLAUDE.md not to read an unchanged file twice.")
    out += ["", "What to do first:"] + [f"  - {t}" for t in tips or ["Nothing stands out. A quota tool would change little."]]
    return "\n".join(out)


def share(s, days):
    """A version to post in public. Built only from the figures named here, so a tool or file name cannot slip in."""
    if not s["requests"]:
        return f"No Claude Code activity found in the last {days} days."
    sh, n = s["shares"], s["sessions"]
    many = "fewer than 10" if n < 10 else f"about {round(n, -1)}"      # an exact count says more about you than it helps
    rows = [(sh["read"], "reading the same conversation again"), (sh["write"], "new content entering the conversation"),
            (sh["output"], "what Claude writes"), (sh["input"], "other input")]
    inside = [(s["big"]["share"], "big text results"), (s["images"]["share"], "results with images"),
              (s["repeated"]["share"], "files read again, unchanged")]
    return "\n".join([f"quota-audit {VERSION}, last {days} days, {many} sessions (estimates)", ""]
                     + [f"  {float(v):5.1f} %  {t}" for v, t in rows]
                     + ["", f"Part of the total caused by tool results: {float(s['results']['share']):.1f} %, including"]
                     + [f"  {float(v):5.1f} %  {t}" for v, t in inside]
                     + ["", "These are shares of past usage, not savings. No tool, file or project names included."])


def compare(old, new, days):
    if not old["requests"] or not new["requests"]:
        return "Not enough activity on both sides of that date to compare."
    rows = [("requests", old["requests"], new["requests"], ""),
            ("average weight of one request", old["per_request"], new["per_request"], ""),
            ("reading the conversation again", old["shares"]["read"], new["shares"]["read"], " %"),
            ("all tool results", old["results"]["share"], new["results"]["share"], " %"),
            ("big text results", old["big"]["share"], new["big"]["share"], " %"),
            ("images", old["images"]["share"], new["images"]["share"], " %"),
            ("files read again, unchanged", old["repeated"]["share"], new["repeated"]["share"], " %")]
    out = [f"Claude Code, up to {days} days before and after that date (estimates)", "",
           f"  {'':32}{'before':>12}{'after':>12}"]
    out += [f"  {n:32}{str(a) + u:>12}{str(b) + u:>12}" for n, a, b, u in rows]
    change = 100 * (new["per_request"] / old["per_request"] - 1) if old["per_request"] else 0
    return "\n".join(out + ["", f"One request weighs {change:+.0f} % after that date.",
                            "This is not proof that one change caused it: different work, models or shorter chats move it too.",
                            "Old logs may have been deleted by Claude Code, which makes 'before' incomplete."])


def collect(root, since, until=0.0):
    scans, known = [], set()
    for folder, _, names in os.walk(root):
        for n in names:
            p = os.path.join(folder, n)
            try:
                if n.endswith(".jsonl") and os.path.getmtime(p) >= since:
                    with open(p, encoding="utf-8", errors="replace") as f:
                        scans.append(scan(f, since, known, until))
            except OSError:
                continue
    return summarise(scans)


def day(text):
    try:
        return time.mktime(time.strptime(text, "%Y-%m-%d"))
    except (ValueError, OverflowError):
        raise argparse.ArgumentTypeError("write the date like 2026-12-14")


def main():
    ap = argparse.ArgumentParser(description="Where did my Claude Code quota go? Offline and read-only.")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--share", action="store_true", help="short report without tool or file names, to post in public")
    ap.add_argument("--root", default=os.path.join(os.path.expanduser("~"), ".claude", "projects"))
    ap.add_argument("--split", type=day, metavar="YYYY-MM-DD", help="compare the --days before and after this day")
    a = ap.parse_args()
    if a.share and (a.json or a.split is not None):
        ap.error("--share cannot be combined with --json or --split")
    span = a.days * 86400
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if a.split is not None:
        old, new = collect(a.root, a.split - span, a.split), collect(a.root, a.split, a.split + span)
        print(json.dumps(dict(before=old, after=new), indent=1) if a.json else compare(old, new, a.days))
        return
    s = collect(a.root, time.time() - span)
    print(json.dumps(s, indent=1) if a.json else share(s, a.days) if a.share else report(s, a.days))


if __name__ == "__main__":
    main()
