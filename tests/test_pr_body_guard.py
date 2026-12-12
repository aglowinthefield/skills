import json
import subprocess
import tempfile
import unittest
from pathlib import Path

GUARD = Path(__file__).resolve().parent.parent / "skills" / "clear-voice" / "scripts" / "pr-body-guard"
PR = "gh pr create --title t"


class PrBodyGuardTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        (self.dir / "clean.md").write_text("Fixes the parser.\n")
        (self.dir / "dirty.md").write_text("We leverage a cache.\n")

    def run_guard(self, command):
        payload = json.dumps({"tool_input": {"command": command}, "cwd": str(self.dir)})
        return subprocess.run([str(GUARD)], input=payload, capture_output=True, text=True)

    def assert_allowed(self, command):
        result = self.run_guard(command)
        self.assertEqual(result.returncode, 0, f"{command!r}: {result.stderr}")

    def assert_blocked(self, command, reason):
        result = self.run_guard(command)
        self.assertEqual(result.returncode, 2, f"{command!r} was allowed")
        self.assertIn(reason, result.stderr)
        self.assertEqual(json.loads(result.stdout)["decision"], "block")

    def test_commands_that_post_no_body_pass(self):
        for command in (
            "git status",
            "gh pr view 12",
            f"{PR}",
            "echo \"gh pr create --fill\"",
        ):
            with self.subTest(command):
                self.assert_allowed(command)

    def test_clean_bodies_pass_wherever_the_command_puts_them(self):
        for command in (
            f"{PR} --body 'Fixes the parser.'",
            f"{PR} --body-file clean.md",
            f"{PR} --body-file - <<'EOF'\nUses `my_var` and $HOME.\nEOF",
            f"cd {self.dir} && {PR} --body-file clean.md",
            "gh issue comment 9 --body-file clean.md",
        ):
            with self.subTest(command):
                self.assert_allowed(command)

    def test_style_breaks_in_the_body_block_with_line_and_rule(self):
        for command in (
            f"{PR} --body 'We leverage a cache.'",
            "gh pr edit 12 --body-file dirty.md",
            f"{PR} --body-file - <<'EOF'\nWe leverage a cache.\nEOF",
            f"bash -lc \"cd /x && {PR} --body 'We leverage a cache.'\"",
            "gh issue comment 9 -b 'We leverage a cache.'",
        ):
            with self.subTest(command):
                self.assert_blocked(command, "body line 1: rule 5")

    def test_bodies_the_guard_cannot_read_block(self):
        for command, reason in (
            (f"{PR} --fill", "--fill and --template"),
            ("gh pr edit 12 -F -", "reads stdin"),
            ("gh pr edit 12 --body-file missing.md", "cannot read missing.md"),
        ):
            with self.subTest(command):
                self.assert_blocked(command, reason)

    def test_bodies_the_shell_would_rewrite_block(self):
        for command in (
            f"{PR} --body \"Adds `x`.\"",
        ):
            with self.subTest(command):
                self.assert_blocked(command, "expand")

    def test_leaked_shell_syntax_in_a_file_blocks(self):
        (self.dir / "leak.md").write_text("$(cat <<EOF\nDone.\nEOF\n")
        self.assert_blocked("gh pr edit 12 --body-file leak.md", "shell syntax leaked")

    def test_unparseable_input_is_not_blocked(self):
        for stdin in ("", "not json", json.dumps({"tool_input": {}}), json.dumps({"tool_input": {"command": "gh 'x"}})):
            with self.subTest(stdin):
                result = subprocess.run([str(GUARD)], input=stdin, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
