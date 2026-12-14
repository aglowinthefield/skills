import json
import subprocess
import tempfile
import unittest
from pathlib import Path

DIGEST = Path(__file__).resolve().parent.parent / "skills" / "session-retro" / "scripts" / "session-digest"

EDIT_SCRIPT = "cd {d} && python3 - <<'EOF'\np='{f}'\ns=open(p).read()\nold='a'\nassert s.count(old)==1\ns=s.replace(old,'b')\nopen(p,'w').write(s)\nEOF"


def message(role, content, **extra):
    return {"type": "message", "message": {"role": role, "content": content, **extra}}


def call(cid, name, args):
    return {"type": "toolCall", "id": cid, "name": name, "arguments": args}


def result(cid, name, text, error=False, nested=None):
    extra = {"toolCallId": cid, "toolName": name, "isError": error}
    if nested:
        extra["nestedCalls"] = {"calls": nested}
    return message("toolResult", [{"type": "text", "text": text}], **extra)


def session(edit_file):
    return [
        {"type": "session", "cwd": "/repo", "timestamp": "2026-12-14T10:00:00Z"},
        message("user", [{"type": "text", "text": "fix the bug"}]),
        message("assistant", [call("c1", "bash", {"command": "cd /repo/x && git rev-parse HEAD^"})]),
        result("c1", "bash", "fatal: ambiguous argument 'HEAD^'\n\nCommand exited with code 128", error=True),
        message("assistant", [call("c2", "bash", {"command": EDIT_SCRIPT.format(d="/repo", f=edit_file)})]),
        result("c2", "bash", ""),
        message("assistant", [call("c3", "codemode", {"code": "await tools.read({path:'/nope'})"})]),
        result("c3", "codemode", "Script failed", error=True,
               nested=[{"name": "read", "status": "error", "arguments": {"path": "/nope"},
                        "error": "ENOENT: no such file or directory, access '/nope'"}]),
        message("assistant", [{"type": "text", "text": "[[Decision]] I'd open a PR. Want me to?"}]),
        message("user", [{"type": "text", "text": "yes"}]),
    ]


def write(directory, name, entries):
    path = Path(directory) / name
    path.write_text("".join(json.dumps(e) + "\n" for e in entries))
    return path


def digest(*args):
    return subprocess.run([str(DIGEST), *map(str, args)], capture_output=True, text=True, check=True).stdout


class SessionDigestTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a = write(tmp.name, "a.jsonl", session("README.md"))
        self.b = write(tmp.name, "b.jsonl", session("server/board.ts"))
        self.out = digest(self.a, self.b)

    def test_failures_group_by_masked_signature_with_exit_code(self):
        self.assertIn("2× bash [2 session(s)] exit 128: fatal: ambiguous argument '…'", self.out)

    def test_failed_calls_inside_codemode_are_reported(self):
        self.assertIn("2× codemode>read [2 session(s)] ENOENT", self.out)

    def test_same_inline_edit_script_on_different_files_clusters(self):
        self.assertIn("2× python3 in 2 session(s)", self.out)

    def test_bare_approval_of_an_ask_is_flagged(self):
        self.assertIn("S1:L9 [[Decision]] I'd open a PR. Want me to?\n    → APPROVED AS-IS: yes", self.out)

    def test_show_prints_the_call_and_its_result(self):
        out = digest(self.a, "--show", 3)
        self.assertIn("git rev-parse HEAD^", out)
        self.assertIn("-- result L4 ERROR\nfatal: ambiguous argument", out)


if __name__ == "__main__":
    unittest.main()
