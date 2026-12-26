"""Offline tests for audit.py, on made-up logs. Run: python -I tests/test_audit.py"""
import base64
import importlib.util
import json
import os
import struct
import subprocess
import sys
import tempfile

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("audit", os.path.join(KIT, "audit.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
fails = 0


def ok(cond, name):
    global fails
    print(("PASS " if cond else "FAIL ") + name)
    fails += not cond


def ask(mid, *tools, read=0, w5=0, h1=0, out=0, inp=0):
    return json.dumps(dict(type="assistant", timestamp="2026-12-20T10:00:00.000Z", message=dict(
        id=mid, usage=dict(input_tokens=inp, output_tokens=out, cache_read_input_tokens=read,
                           cache_creation_input_tokens=w5 + h1, cache_creation=dict(ephemeral_1h_input_tokens=h1)),
        content=[dict(type="tool_use", id=t, name=n, input=i) for t, n, i in tools])))


def res(tid, content):
    return json.dumps(dict(type="user", timestamp="2026-12-20T10:00:01.000Z",
                           message=dict(content=[dict(type="tool_result", tool_use_id=tid, content=content)])))


R = ("Read", {"file_path": "C:\\secret-client\\a.log"})
# token weights: 100 + 1000*1.25 + 1000*2 + 10000*0.1 + 100*5
t = audit.scan([ask("m1", read=10000, w5=1000, h1=1000, out=100, inp=100)])["total"]
ok(t == dict(input=100, write=3250, read=1000, output=500), "weights")
ok(audit.scan([ask("m1", out=1), ask("m1", out=9)])["total"]["output"] == 45, "one answer on two lines counts once")
# carried cost: 1000 tokens written (1.25), then read again by 2 later requests
s = audit.scan([ask("m1", ("t1", *R), w5=10), res("t1", "x" * 4000), ask("m2"), ask("m3"), ask("m4")])
ok(abs(s["results"][0]["cost"] - 1000 * (1.25 + 0.2)) < 1e-6, "a result is paid again by later requests")
cut = json.dumps(dict(type="system", subtype="compact_boundary"))
s = audit.scan([ask("m1", ("t1", *R), w5=10), res("t1", "x" * 4000), ask("m2"), cut, ask("m3"), ask("m4")])
ok(abs(s["results"][0]["cost"] - 1250) < 1e-6, "a compaction ends the carried cost")
# repeated reads
two = [ask("m1", ("t1", *R)), res("t1", "same"), ask("m2", ("t2", *R))]
ok(audit.scan(two + [res("t2", "same")])["results"][1]["again"], "same read twice is seen")
ok(not audit.scan(two + [res("t2", "changed")])["results"][1]["again"], "changed file is not a repeat")
# copies in a resumed session
known, log = set(), [ask("m1", ("t1", *R), out=10), res("t1", "x" * 400)]
a, b = audit.scan(log, 0, known), audit.scan(log, 0, known)
ok(a["requests"] == 1 and b["requests"] == 0 and not b["results"], "a resumed session is not counted twice")
# images
png = base64.b64encode(b"\x89PNG\r\n\x1a\n" + b"\0\0\0\rIHDR" + struct.pack(">II", 1500, 1000) + b"\0" * 20).decode()
ok(audit.image_size(png) == (1500, 1000), "PNG size")
jpg = base64.b64encode(b"\xff\xd8\xff\xe0\x00\x04ab\xff\xc0\x00\x11\x08" + struct.pack(">HH", 600, 800) + b"\0" * 20).decode()
ok(audit.image_size(jpg) == (800, 600), "JPEG size")
ok(audit.image_size("!!") is None and audit.image_size(None) is None, "bad image does not crash")
ok(audit.measure([dict(type="image", source=dict(data=png))])[1] == 2000, "image tokens")
# broken input, dates, privacy
ok(audit.scan(["{", "[]", "3", '{"type":"user","message":"x"}', ""])["requests"] == 0, "broken lines are skipped")
ok(audit.scan([ask("m1")], since=audit.stamp("2026-12-21T00:00:00"))["requests"] == 0, "old messages are left out")
text = audit.report(audit.summarise([s]), 7)
ok("secret-client" not in text and "a.log" in text, "report shows file names, not paths")
s = audit.scan([ask("m1", ("t1", "Bash", {"command": "curl -H token123"})), res("t1", "private words")])
ok(not any(w in json.dumps(audit.summarise([s])) for w in ("token123", "private words")), "no command or content printed")
with tempfile.TemporaryDirectory() as d:
    r = subprocess.run([sys.executable, "-I", os.path.join(KIT, "audit.py"), "--root", d], capture_output=True, text=True)
    ok(r.returncode == 0 and "No Claude Code activity" in r.stdout, "empty folder")
# before / after
late = ask("m9", read=5000).replace("2026-12-20", "2026-12-22")
mid = audit.stamp("2026-12-21T00:00:00")
both = [ask("m1", read=10000), late]
a, b = audit.summarise([audit.scan(both, 0, None, mid)]), audit.summarise([audit.scan(both, mid)])
ok((a["requests"], a["per_request"], b["requests"], b["per_request"]) == (1, 1000, 1, 500), "each side counts its own requests")
ok("-50 %" in audit.compare(a, b, 7) and "not proof" in audit.compare(a, b, 7), "comparison shows the change and its limit")
ok("Not enough" in audit.compare(a, audit.summarise([]), 7), "nothing to compare is said")
with tempfile.TemporaryDirectory() as d:
    with open(os.path.join(d, "s.jsonl"), "w", encoding="utf-8") as f:
        f.write("\n".join(both))
    cmd = [sys.executable, "-I", os.path.join(KIT, "audit.py"), "--root", d, "--split"]
    r = subprocess.run(cmd + ["2026-12-21"], capture_output=True, text=True)
    ok(r.returncode == 0 and "-50 %" in r.stdout, "--split from the command line")
    r = subprocess.run(cmd + ["14/12/2026"], capture_output=True, text=True)
    ok(r.returncode == 2 and "2026-12-14" in r.stderr, "a bad date gets a clear message")
# --share: nothing personal, whatever the logs hold
with tempfile.TemporaryDirectory() as d:
    names = [("t1", "mcp__acme-secret__find", {"file_path": "C:\\Users\\jane\\client-x.log"}), ("t2", "Read", {"file_path": "/home/jane/plan.md"})]
    with open(os.path.join(d, "s.jsonl"), "w", encoding="utf-8") as f:
        f.write("\n".join([ask("m1", *names, read=10000, out=100), res("t1", "x" * 40000), res("t2", "private words")]))
    cmd = [sys.executable, "-I", os.path.join(KIT, "audit.py"), "--root", d, "--days", "365"]
    full = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8").stdout
    r = subprocess.run(cmd + ["--share"], capture_output=True, text=True, encoding="utf-8")
    ok("acme-secret" in full and "client-x.log" in full, "the normal report does show these names")
    ok(r.returncode == 0 and "66.7 %" in r.stdout and not any(w in r.stdout for w in ("acme", "mcp__", "client-x", "jane", "plan.md", "private", d)),
       "--share shows figures and none of the names")
    ok("fewer than 10 sessions" in r.stdout, "--share does not give a small exact session count")
    ok(subprocess.run(cmd + ["--share", "--json"], capture_output=True).returncode == 2, "--share refuses --json, which holds names")
with open(os.path.join(KIT, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
    ok(json.load(f)["version"] == audit.VERSION, "same version in the script and the plugin")
print(f"{fails} failure(s)")
sys.exit(bool(fails))
