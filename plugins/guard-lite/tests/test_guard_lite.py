"""Run: python -I tests/test_guard_lite.py  (from the guard-lite folder)."""
import json
import os
import subprocess
import sys
import unittest

HOOK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hooks", "guard_lite.py")
sys.path.insert(0, os.path.dirname(HOOK))
import guard_lite  # noqa: E402

CLI = "claude"  # kept apart so this file can be written by tools that watch for the CLI call


class Check(unittest.TestCase):
    def test_blocks(self):
        for cmd in [f"{CLI} -p 'sum this'", f"{CLI} --print hi", f"npx {CLI} -p x", f"cat log | {CLI} -p 'x'",
                    f"env A=1 {CLI} -p x", f"FOO=1 {CLI} --model opus -p x", f"/usr/local/bin/{CLI} -p x",
                    f"git status && {CLI}.exe -p x", f"{CLI} --print=json x", f"sudo {CLI} -p x",
                    f"X=$({CLI} -p hi)", f'bash -lc "cd x && {CLI} -p hi"', f"cmd /c {CLI} -p hi",
                    f"# don't\n{CLI} -p x", f"({CLI} -p x)"]:
            self.assertIsNotNone(guard_lite.check(cmd), cmd)

    def test_allows(self):
        for cmd in ["git status", "ls -p", f"echo {CLI}", f"{CLI} --version", f"{CLI} plugin list",
                    f"grep -- '{CLI} -p' notes.md", f"QSK_LLM_OK=1 {CLI} -p x", "", "python -p",
                    f"cat > n.md <<'E'\n{CLI} -p x\nE", f"git commit -m 'about $({CLI} -p x)'"]:
            self.assertIsNone(guard_lite.check(cmd), cmd)

    def _run(self, payload):
        return subprocess.run([sys.executable, "-I", HOOK], input=payload, capture_output=True, text=True,
                              timeout=20)

    def test_hook_denies_json(self):
        r = self._run(json.dumps({"tool_name": "Bash", "tool_input": {"command": f"{CLI} -p hi"}}))
        self.assertEqual(r.returncode, 0)
        out = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertEqual(out["permissionDecision"], "deny")

    def test_hook_allows_silently(self):
        r = self._run(json.dumps({"tool_name": "Bash", "tool_input": {"command": "git status"}}))
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_hook_fails_open(self):
        r = self._run("not json")
        self.assertEqual((r.returncode, r.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main(verbosity=1)
