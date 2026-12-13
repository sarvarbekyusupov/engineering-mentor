import datetime as dt
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import install
sys.path.insert(0, str(install.SOURCE / "scripts"))
import journal

TODAY = dt.date(2026, 1, 20)


def event(result="right", hint=0, card="replay", sid="attempt-a"):
    return {"id": sid, "mode": "quiz", "state": "study", "answers": [
        {"card": card, "topic": "retry", "q": "How many rows?", "a": "Only one row.",
         "source": "Example AC1", "hint": hint, "result": result}]}


def scheduled(*history):
    return journal.cards(history)["replay"]["due"]


class Schedule(unittest.TestCase):
    def test_initial_intervals(self):
        for grade, hint, days in [("wrong", 0, 1), ("partial", 0, 3), ("right", 0, 7), ("right", 2, 3)]:
            self.assertEqual(scheduled((TODAY, event(grade, hint))), TODAY + dt.timedelta(days))

    def test_due_review_sequence(self):
        day = TODAY
        history = [(day, event("wrong"))]
        for delay in [1, 3, 7, 14, 30, 30]:
            self.assertEqual(scheduled(*history), day + dt.timedelta(delay))
            day += dt.timedelta(delay)
            history.append((day, event()))
        self.assertEqual(scheduled(*history, (day, event("wrong"))), day + dt.timedelta(1))

    def test_skip_and_early_practice(self):
        first = (TODAY, event("wrong"))
        self.assertEqual(scheduled(first, (TODAY, event())), TODAY + dt.timedelta(1))
        self.assertEqual(scheduled(first, (TODAY, event("partial"))), TODAY + dt.timedelta(1))
        self.assertEqual(scheduled(first, (TODAY, event("skip", 5))), TODAY + dt.timedelta(1))
        self.assertEqual(journal.cards([(TODAY, event("skip"))]), {})

    def test_oldest_first_and_hidden_answer(self):
        history = [(TODAY - dt.timedelta(10), event(card="old")), (TODAY - dt.timedelta(7), event()),
                   (TODAY, event(card="future"))]
        rows = journal.queue(history, TODAY)
        self.assertEqual([q["card"] for q in rows], ["old", "replay"])
        self.assertNotIn("Only one row", str(rows))
        self.assertEqual(journal.queue(history, TODAY, topic="another"), [])
        self.assertEqual(len(journal.queue(history, TODAY, limit=1)), 1)

    def test_weekly_bounds_and_approach(self):
        history = [(TODAY - dt.timedelta(7), event("wrong")), (TODAY - dt.timedelta(6), event("partial")),
                   (TODAY, event("right", 2)), (TODAY, event("skip", 5)),
                   (TODAY, dict(id="task", mode="mentor", state="done", approach="independent"))]
        stats = journal.report(history, TODAY, True)
        self.assertEqual(stats["graded"], 2)
        self.assertEqual(stats["assisted"], 1)
        self.assertEqual(stats["unaided_right"], 0)
        self.assertEqual(stats["approaches"]["independent"], 1)
        self.assertEqual(stats["skip"], 1)
        self.assertEqual(stats["wrong"], 0)
        self.assertEqual(journal.report(history, TODAY)["wrong"], 1)

    def test_history_window(self):
        stats = journal.report([(TODAY, event("partial"))] * 7, TODAY)
        self.assertEqual(len(stats["topics"]["retry"]["last5"]), 5)

    def test_invalid_and_revealed(self):
        item = event()
        item["answers"] *= 2
        for bad in [event("right", 5), event("right", True), event("ok"), item, event(card="../no"),
                    dict(event(), lesson="token=example"), dict(event(), lesson="name@example.com"),
                    dict(event(), raw="extra"), dict(event(), lesson="https://private.example/")]:
            with self.assertRaises(ValueError):
                journal.validate(bad)

    def test_retry_safety(self):
        with sqlite3.connect(":memory:") as db:
            self.assertEqual(journal.insert(db, event(), TODAY)["status"], "saved")
            self.assertEqual(journal.insert(db, event(), TODAY)["status"], "unchanged")
            with self.assertRaises(ValueError):
                journal.insert(db, event("wrong"), TODAY)
            self.assertEqual(db.execute("select count(*) from sessions").fetchone()[0], 1)


class Installation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="mentor test ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.home = self.root / "home"
        self.home.mkdir()
        self.project = self.root / "project"
        self.project.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                        LEARNING_NOTES_DIR=str(self.root / "private"))
        for var in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"):
            self.env.pop(var, None)

    def invoke(self, script, *args, data=None, fail=False):
        proc = subprocess.run([sys.executable, "-B", str(script), *args], cwd=self.project,
                              env=self.env, text=True, input=data, capture_output=True)
        self.assertEqual(proc.returncode != 0, fail, proc.stderr + proc.stdout)
        return proc.stdout

    def setup_tool(self, *args, fail=False):
        return self.invoke(ROOT / "install.py", *args, fail=fail)

    def test_global_install_recheck_and_cross_client_history(self):
        self.setup_tool("--dry-run")
        self.assertEqual(list(self.home.iterdir()), [])
        self.setup_tool("--check", fail=True)
        self.setup_tool()
        self.setup_tool()
        self.setup_tool("--check")
        clients = list(install.destinations(self.home))
        self.assertEqual(len(clients), 3)
        codex, claude, agy = [p / "scripts/journal.py" for p in clients]
        self.assertIn("saved", self.invoke(codex, "record", data=json.dumps(event())))
        self.assertEqual(json.loads(self.invoke(claude, "progress"))["right"], 1)
        self.assertEqual(json.loads(self.invoke(agy, "answer", "replay"))["a"], "Only one row.")
        self.assertEqual(json.loads(self.invoke(agy, "due")), [])
        self.assertEqual(json.loads(self.invoke(agy, "weekly"))["sessions"], 1)
        self.assertEqual(json.loads(self.invoke(claude, "--project", "other", "progress"))["sessions"], 0)

    def test_conflict_stops_all_destinations(self):
        target = self.home / ".claude/skills/engineering-mentor/SKILL.md"
        target.parent.mkdir(parents=True)
        target.write_text("existing")
        self.setup_tool(fail=True)
        self.assertEqual(target.read_text(), "existing")
        self.assertFalse((self.home / ".agents").exists())

    def test_preference_shared_and_disable_keeps_history(self):
        self.setup_tool()
        one, two, three = [p / "scripts/journal.py" for p in install.destinations(self.home)]
        self.assertFalse(json.loads(self.invoke(one, "where"))["auto_save"])
        self.assertTrue(json.loads(self.invoke(one, "enable"))["auto_save"])
        self.assertTrue(json.loads(self.invoke(two, "where"))["auto_save"])
        self.invoke(two, "record", data=json.dumps(event()))
        state = json.loads(self.invoke(three, "disable"))
        self.assertFalse(state["auto_save"])
        self.assertTrue(state["history"])
        self.assertFalse(json.loads(self.invoke(one, "where"))["auto_save"])
        self.assertEqual(json.loads(self.invoke(three, "progress"))["sessions"], 1)

    def test_project_install(self):
        self.setup_tool("--project", str(self.project))
        for part in [".agents", ".claude"]:
            self.assertTrue((self.project / part / "skills/engineering-mentor/SKILL.md").exists())
        self.assertEqual(list(self.home.iterdir()), [])

    def test_read_only_and_bad_input(self):
        helper = install.SOURCE / "scripts/journal.py"
        self.invoke(helper, "where")
        self.invoke(helper, "weekly")
        self.invoke(helper, "record", data="{}", fail=True)
        self.invoke(helper, "--project", "../outside", "where", fail=True)
        self.assertFalse((self.root / "private").exists())

    def test_no_notes_in_project_or_git(self):
        helper = install.SOURCE / "scripts/journal.py"
        self.env["LEARNING_NOTES_DIR"] = str(self.project / "private")
        self.invoke(helper, "record", data=json.dumps(event()), fail=True)
        self.assertFalse((self.project / "private").exists())
        (self.home / ".git").mkdir()
        self.env["LEARNING_NOTES_DIR"] = str(self.home / "private")
        self.invoke(helper, "record", data=json.dumps(event()), fail=True)
        self.assertFalse((self.home / "private").exists())

    def test_subdirectory_and_worktree_share_identity(self):
        if not install.shutil.which("git"):
            self.skipTest("Git not available")
        def git(*args):
            subprocess.run(["git", *args], env=self.env, cwd=self.project, check=True,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        git("init", "-q")
        git("-c", "user.name=Test", "-c", "user.email=test@example.org", "-c", "commit.gpgsign=false",
            "commit", "-q", "--allow-empty", "-m", "fixture")
        helper = install.SOURCE / "scripts/journal.py"
        notebook = self.invoke(helper, "where")
        other = self.root / "linked"
        git("worktree", "add", "--detach", str(other))
        self.project = self.project / "subdirectory"
        self.project.mkdir()
        self.assertEqual(self.invoke(helper, "where"), notebook)
        self.project = other
        self.assertEqual(self.invoke(helper, "where"), notebook)


if __name__ == "__main__":
    unittest.main()
