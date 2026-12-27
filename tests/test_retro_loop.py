import json
import os
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

LOOP = Path(__file__).resolve().parent.parent / "skills" / "session-retro" / "scripts" / "retro-loop"
NOW = datetime.now(timezone.utc)
KILLED = "Command exited with code 143"


def ago(days):
    return (NOW - timedelta(days=days)).isoformat()


class RetroLoopTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.sessions, self.state = self.tmp / "sessions", self.tmp / "state"
        self.sessions.mkdir()
        self.state.mkdir()
        (self.tmp / "settings.json").write_text(json.dumps({"enabledModels": ["anthropic/claude-x", "openai/gpt-x"]}))
        self.count = 0

    def run_loop(self, *args, **env):
        return subprocess.run([str(LOOP), *map(str, args)], capture_output=True, text=True, env={
            **os.environ, "RETRO_SESSIONS": str(self.sessions), "RETRO_STATE": str(self.state),
            "RETRO_SETTINGS": str(self.tmp / "settings.json"), **env})

    def ok(self, *args, **env):
        out = self.run_loop(*args, **env)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    def refused(self, why, *args, **env):
        out = self.run_loop(*args, **env)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn(why, out.stderr)

    def session(self, days, command="pkill -f x", output=KILLED, slug="--repo--", child_of=None, error=True, tool="bash", args=None):
        """Write a transcript with one shell call, and return its path under the sessions folder."""
        self.count += 1
        name = f"{child_of}/run-0/session.jsonl" if child_of else f"2026_s{self.count}.jsonl"
        path = self.sessions / slug / name
        path.parent.mkdir(parents=True, exist_ok=True)
        entries = [
            {"role": "user", "content": f"message {self.count}"},
            {"role": "assistant", "content": [{"type": "toolCall", "id": "c", "name": tool, "arguments": args or {"command": command}}]},
            {"role": "toolResult", "toolCallId": "c", "toolName": tool, "isError": error, "content": [{"type": "text", "text": output}]},
        ]
        path.write_text("".join(json.dumps({"timestamp": ago(days), "message": m}) + "\n" for m in entries))
        os.utime(path, ((NOW - timedelta(days=days)).timestamp(),) * 2)
        return f"{slug}/{name}"

    def log(self, *entries):
        with open(self.state / "ledger.jsonl", "a") as fh:
            for e in entries:
                fh.write(json.dumps({"at": NOW.isoformat(), **e}) + "\n")

    def events(self):
        return [json.loads(l) for l in (self.state / "ledger.jsonl").read_text().splitlines()]

    def proposal(self, **changes):
        path = self.tmp / "proposal.json"
        path.write_text(json.dumps({
            "id": "no-pkill", "title": "Stop pkill -f", "home": "AGENTS.md", "change": "Never use pkill -f", "cost": "a turn",
            "covered": "nothing", "since": ago(7), "hit": r"pkill -f[\s\S]*=>[\s\S]*code 143",
            "challenge": {"model": "openai/gpt-x", "verdict": "stands", "reason": "I reopened the calls and the shell died."},
            **changes}))
        return path

    def test_a_pattern_in_three_sessions_on_two_days_is_recorded(self):
        for days in (1, 2, 3):
            self.session(days)
        self.ok("propose", self.proposal())
        self.assertEqual([(e["event"], e["roots"]) for e in self.events()], [("proposed", 3)])

    def test_subagents_and_card_retries_count_once(self):
        card = "--topiary-worktrees-01234567-89ab-cdef-0123-456789abcdef--"
        self.session(1)
        self.session(2, child_of="2026_s1")
        self.session(3, slug=card)
        self.session(4, slug=card)
        self.refused("seen in 2 roots", "propose", self.proposal())

    def test_failures_from_before_the_last_fix_do_not_count(self):
        for days in (1, 5, 6):
            self.session(days)
        self.refused("seen in 1 roots", "propose", self.proposal(since=ago(2)))

    def test_the_loops_own_sessions_are_never_read(self):
        for days in (1, 2, 3):
            self.session(days, slug="--home-t-.local-state-retro-loop--")
        self.refused("seen in 0 roots", "propose", self.proposal())

    def test_proposal_needs_a_challenge_from_another_enabled_family(self):
        for days in (1, 2, 3):
            self.session(days)
        reason = {"verdict": "stands", "reason": "I reopened the calls and the shell died."}
        for challenge in (None, {**reason, "model": "anthropic/claude-x"}, {**reason, "model": "openai/not-enabled"}):
            self.refused("another family", "propose", self.proposal(challenge=challenge))

    def test_a_rejected_idea_is_not_proposed_again(self):
        for days in (1, 2, 3):
            self.session(days)
        self.ok("propose", self.proposal())
        self.ok("answer", "no-pkill", "no", "not worth it")
        self.refused("already proposed and is rejected", "propose", self.proposal())

    def test_nothing_new_is_proposed_while_three_wait(self):
        for days in (1, 2, 3):
            self.session(days)
        self.log(*({"event": "proposed", "id": f"p{i}", "title": "t"} for i in range(3)), {"event": "finished"})
        self.refused("already wait for an answer", "propose", self.proposal())

    def test_cites_stand_in_for_a_pattern_and_must_be_real(self):
        cites = [f"{self.session(days)}:1" for days in (1, 2, 3)]
        self.refused("does not point at an entry", "propose", self.proposal(hit="", cites=[*cites, "../../etc/passwd:1"]))
        for i, cite in enumerate(cites):
            header = self.sessions / f"--repo--/2026_h{i}.jsonl"
            header.write_text(json.dumps({"type": "session", "timestamp": ago(i)}) + "\n")
        self.refused("does not point at an entry", "propose", self.proposal(hit="", cites=[f"--repo--/2026_h{i}.jsonl:1" for i in range(3)]))
        future = [f"{self.session(-days)}:1" for days in (1, 2, 3)]
        self.refused("does not point at an entry", "propose", self.proposal(hit="", cites=future))
        self.ok("propose", self.proposal(hit="", cites=cites))

    def landed(self, days, **extra):
        self.log({"event": "proposed", "id": "p", "title": "t", "home": "h", "change": "c", "hit": r"=>[\s\S]*code 143", **extra},
                 {"event": "answered", "id": "p", "answer": "yes"}, {"event": "landed", "id": "p", "at": ago(days)})

    def test_a_fix_worked_when_its_rate_halved(self):
        self.landed(15)
        for _ in range(4):
            self.session(20)
        for i in range(10):
            self.session(5, output=KILLED if i < 5 else "fine")
        self.assertIn("worked. 4 of 4 roots before, 5 of 10 after", self.ok("measure", "p"))

    def test_a_fix_failed_when_its_rate_held(self):
        self.landed(15)
        self.session(20)
        for i in range(10):
            self.session(5, output=KILLED if i < 6 else "fine")
        self.assertIn("failed", self.ok("measure", "p"))

    def test_a_skill_nobody_loads_did_not_work(self):
        self.landed(15, skill="new-skill")
        self.session(20)
        for _ in range(10):
            self.session(5, output="fine")
        for i in range(4):
            tool, error = ("read", True) if i < 2 else ("grep", False)
            self.session(5, output="x", error=error, tool=tool, args={"path": "/x/new-skill/SKILL.md"}, child_of=f"2026_s{i + 2}")
        self.assertIn("failed", self.ok("measure", "p"))

    def test_a_skill_two_sessions_loaded_worked(self):
        self.landed(15, skill="new-skill")
        self.session(20)
        for i in range(10):
            path = self.session(5, output="fine", error=False)
            if i < 2:
                self.session(5, output="text", error=False, tool="read", args={"path": "/x/new-skill/SKILL.md"}, child_of=Path(path).stem)
        self.assertIn("worked", self.ok("measure", "p"))

    def test_a_fix_is_not_measured_early_or_on_too_few_sessions(self):
        self.landed(3)
        self.refused("measure it from", "measure", "p")
        self.log({"event": "landed", "id": "p", "at": ago(15)})
        self.session(5, output="fine")
        self.assertIn("unclear", self.ok("measure", "p"))

    def test_sessions_after_the_trial_do_not_change_the_result(self):
        self.landed(20)
        self.session(25)
        for i in range(10):
            self.session(10, output=KILLED if i < 6 else "fine")
        for _ in range(3):
            self.session(1, output="fine")
        self.assertIn("failed. 1 of 1 roots before, 6 of 10 after", self.ok("measure", "p"))

    def test_a_judged_fix_meets_the_same_bar(self):
        self.landed(15, hit="")
        self.refused("give both counts", "judge", "p", "worked", "1/20", "looks better")
        self.assertIn("unclear", self.ok("judge", "p", "4/30", "0/3", "read them"))
        self.log({"event": "landed", "id": "p", "at": ago(15)})
        self.assertIn("worked", self.ok("judge", "p", "4/20", "2/20", "read them"))
        self.log({"event": "landed", "id": "p", "at": ago(15)})
        self.assertIn("unclear", self.ok("judge", "p", "4/20", "0/0", "nothing to read"))

    def test_a_judged_skill_needs_loads_in_the_sessions_it_was_for(self):
        self.landed(15, hit="", skill="new-skill")
        for _ in range(2):
            self.session(5, output="text", error=False, tool="read", args={"path": "/x/new-skill/SKILL.md"})
        self.refused("list each root", "judge", "p", "4/20", "0/10", "read them")
        self.assertIn("failed", self.ok("judge", "p", "4/20", "0/10", "read them", *(f"other{i}" for i in range(10))))
        self.log({"event": "landed", "id": "p", "at": ago(15)})
        self.assertIn("worked", self.ok("judge", "p", "4/20", "0/10", "read them", "s1", "s2", *(f"other{i}" for i in range(8))))

    def test_eight_runs_without_three_working_fixes_turns_it_off(self):
        self.log(*[{"event": "finished", "through": ago(1)}] * 7)
        self.log({"event": "proposed", "id": "p", "title": "t", "pilot": True, "home": "h", "change": "c"})
        self.log({"event": "answered", "id": "p", "answer": "yes", "at": ago(-1)})
        self.ok("leads")
        self.assertIn("OFF: 0 fixes worked by run 8", self.ok("finish", "done"))
        self.log(*({"event": "proposed", "id": f"w{i}", "title": "t"} for i in range(3)),
                 *({"event": "measured", "id": f"w{i}", "result": "worked"} for i in range(3)))
        self.assertIn("OFF: 0 fixes worked by run 8", self.ok("leads"))

    def test_four_runs_with_nothing_accepted_turns_it_off(self):
        self.log(*[{"event": "finished", "through": ago(1)}] * 4)
        self.assertIn("OFF: nothing was accepted", self.ok("leads", INVOCATION_ID="a"))
        self.ok("check-finished", INVOCATION_ID="a")
        self.log({"event": "proposed", "id": "p", "title": "t", "home": "h", "change": "c"})
        self.ok("answer", "p", "yes", "ok")
        self.assertIn("OFF: nothing was accepted", self.ok("status"))

    def test_status_says_when_runs_stopped(self):
        self.log({"event": "finished", "at": ago(15)})
        self.assertIn("STALE", self.ok("status"))

    def test_leads_start_where_the_last_run_stopped(self):
        self.session(5, output="old failure")
        for _ in range(3):
            self.session(1, output="new failure")
        self.log({"event": "finished", "through": ago(2)})
        out = self.ok("leads")
        self.assertIn("3 roots, 3 files", out)
        folder = self.state / "leads"
        self.assertIn("## 3 roots, 3 calls: bash new failure", (folder / "failures.txt").read_text())
        self.assertNotIn("message 1\n", (folder / "operator.txt").read_text())
        self.ok("finish", "done")
        self.assertFalse(folder.exists())

    def test_leads_hold_no_emails_or_phone_numbers(self):
        for _ in range(3):
            self.session(1, command="find ada@example.com or +15555550123 or 555-555-0123")
        self.ok("leads")
        self.assertIn("find <email> or <phone> or <phone>", (self.state / "leads/failures.txt").read_text())

    def test_only_the_service_run_that_finished_passes(self):
        self.refused("did not finish", "check-finished", INVOCATION_ID="a")
        self.refused("run leads first", "finish", "done")
        self.ok("leads", INVOCATION_ID="crashed")
        self.refused("run leads first", "finish", "done", INVOCATION_ID="a")
        self.ok("leads", INVOCATION_ID="a")
        self.ok("finish", "nothing found", INVOCATION_ID="a")
        self.ok("check-finished", INVOCATION_ID="a")
        self.refused("did not finish", "check-finished", INVOCATION_ID="b")


if __name__ == "__main__":
    unittest.main()
