#!/usr/bin/env python3
"""Optional private, project-scoped learning history. Python 3.9+, standard library."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys

INTERVALS = (1, 3, 7, 14, 30)
MODES = "fast normal deep mentor exam quiz review explain analyze".split()
APPROACHES = ("independent", "guided", "shown", "unknown")
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,79}")
PRIVATE = re.compile(
    r"(?i)https?://|-----BEGIN [A-Z ]*PRIVATE KEY|(?:password|secret|token|api[_-]?key)\s*[:=]"
    r"|(?:sk-|ghp_|xox[bpa]-|AKIA)[a-zA-Z0-9_-]{12,}|[\w.+-]+@[\w.-]+\.\w+|\bbearer\s+\S+"
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def slug(value):
    require(isinstance(value, str) and SLUG.fullmatch(value), "Invalid lower-case ID")
    return value


def project_root():
    # Share a journal between worktrees of the same checkout.
    for option in ("--git-common-dir", "--show-toplevel"):
        try:
            raw = subprocess.check_output(
                ["git", "rev-parse", option], text=True, stderr=subprocess.DEVNULL, timeout=4
            ).strip()
            root = Path(raw).resolve()
            return root.parent if root.name == ".git" else root
        except (OSError, subprocess.SubprocessError):
            continue
    return Path.cwd().resolve()


def location(project):
    project_dir = project_root()
    if project is None:
        project = "project-" + hashlib.sha256(os.fsencode(project_dir)).hexdigest()[:16]
    root = Path(os.environ.get("LEARNING_NOTES_DIR") or "~/dev-learning").expanduser()
    require(root.is_absolute(), "Use an absolute notes directory")
    folder = root.resolve() / slug(project)
    require(not folder.is_symlink(), "Refusing a linked project directory")
    require(folder != project_dir and project_dir not in folder.parents, "Choose a location outside the project")
    for ancestor in (folder, *folder.parents):
        require(not (ancestor / ".git").exists(), "Choose a location outside Git")
    return folder


def validate(event):
    require(isinstance(event, dict), "Expected an object")
    allowed = {"id", "mode", "state", "approach", "lesson", "answers"}
    require(set(event) <= allowed, "Unknown session field")
    slug(event.get("id"))
    require(event.get("mode") in MODES, "Unknown mode")
    require(event.get("state") in ("done", "paused", "study"), "Invalid state")
    require(event.get("approach", "unknown") in APPROACHES, "Unknown approach")
    lesson = event.get("lesson", "")
    require(isinstance(lesson, str) and len(lesson) <= 400, "Use a short lesson")
    answers = event.get("answers", [])
    require(isinstance(answers, list) and len(answers) <= 50, "Invalid answer list")
    seen = set()
    for answer in answers:
        require(isinstance(answer, dict), "Expected an answer object")
        require(set(answer) == {"card", "topic", "q", "a", "source", "result", "hint"}, "Invalid answer fields")
        key = slug(answer["card"])
        slug(answer["topic"])
        require(key not in seen, "Record each card once per session")
        seen.add(key)
        for field in ("q", "a", "source"):
            value = answer[field]
            require(isinstance(value, str) and value.strip() and len(value) <= 500, "Missing or long " + field)
        require(answer["result"] in ("right", "partial", "wrong", "skip"), "Invalid result")
        require(type(answer["hint"]) is int and 0 <= answer["hint"] <= 5, "Invalid hint")
        require(answer["hint"] < 5 or answer["result"] == "skip", "Do not grade a revealed answer")
    require(not PRIVATE.search(json.dumps(event, ensure_ascii=False)), "Remove possible private data")
    return event


def insert(connection, event, today):
    validate(event)
    payload = json.dumps(event, ensure_ascii=False, sort_keys=True)
    with connection:
        connection.execute("CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, day TEXT, body TEXT)")
        stored = connection.execute(
            "INSERT OR IGNORE INTO sessions VALUES (?,?,?)", (event["id"], today.isoformat(), payload)
        ).rowcount
        if not stored:
            old = connection.execute("SELECT body FROM sessions WHERE id=?", (event["id"],)).fetchone()
            require(old[0] == payload, "Session ID already used with different data")
    return {"status": "saved" if stored else "unchanged", "id": event["id"]}


def ensure_private(folder):
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.name == "posix":
        require(not folder.stat().st_mode & 0o077, "Choose a private project directory (0700)")


def settings(folder, action="where"):
    flag = folder / "automatic-notes-v1"
    require(not flag.is_symlink(), "Refusing a linked preference")
    if flag.exists():
        require(flag.is_file() and flag.read_bytes() == b"enabled\n", "Unknown preference contents")
        if action == "disable":
            flag.unlink()
    elif action == "enable":
        ensure_private(folder)
        with flag.open("xb") as stream:
            stream.write(b"enabled\n")
    return {"directory": str(folder), "history": (folder / "history.sqlite3").is_file(),
            "auto_save": flag.is_file()}


def load(folder, event=None):
    db = folder / "history.sqlite3"
    require(not db.is_symlink(), "Refusing a linked history file")
    if event is not None:
        validate(event)
        ensure_private(folder)
        con = sqlite3.connect(str(db), timeout=6)
    elif not db.exists():
        return []
    else:
        con = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
    try:
        if event is not None:
            return insert(con, event, dt.date.today())
        return [(dt.date.fromisoformat(day), validate(json.loads(body))) for day, body in
                con.execute("SELECT day, body FROM sessions ORDER BY day, rowid")]
    finally:
        con.close()


def cards(history):
    latest = {}
    for day, event in history:
        for answer in event.get("answers", []):
            result, key = answer["result"], answer["card"]
            if result == "skip":
                continue
            prev = latest.get(key)
            if result == "wrong":
                delay = 1
            elif result == "partial" or answer["hint"]:
                delay = 3
            elif not prev:
                delay = 7
            elif day < prev["due"]:
                # Early practice cannot push an existing review further away.
                delay = prev["delay"]
                latest[key] = dict(answer, due=prev["due"], delay=delay)
                continue
            else:
                delay = INTERVALS[min(INTERVALS.index(prev["delay"]) + 1, len(INTERVALS) - 1)]
            due = day + dt.timedelta(days=delay)
            if prev and day < prev["due"]:
                due = min(due, prev["due"])
                delay = min(delay, prev["delay"])
            latest[key] = dict(answer, due=due, delay=delay)
    return latest


def queue(history, today, topic=None, limit=8):
    items = sorted(cards(history).values(), key=lambda item: (item["due"], item["card"]))
    return [{k: item[k] for k in ("card", "topic", "q", "source", "due")}
            for item in items if item["due"] <= today and (not topic or item["topic"] == topic)][:limit]


def report(history, today, weekly=False):
    start = today - dt.timedelta(days=6) if weekly else None
    stats = dict(sessions=0, done=0, paused=0, graded=0, right=0, partial=0, wrong=0,
                 skip=0, assisted=0, unaided_right=0, approaches={k: 0 for k in APPROACHES},
                 topics={}, recent_lessons=[])
    for day, item in history:
        if day > today or (start and day < start):
            continue
        stats["sessions"] += 1
        if item["state"] != "study":
            stats[item["state"]] += 1
            stats["approaches"][item.get("approach", "unknown")] += 1
        if item.get("lesson"):
            stats["recent_lessons"].append([day, item["lesson"]])
        for answer in item.get("answers", []):
            result, hint = answer["result"], answer["hint"]
            stats[result] += 1
            if result == "skip":
                continue
            stats["graded"] += 1
            stats["assisted"] += int(hint > 0)
            stats["unaided_right"] += int(result == "right" and not hint)
            topic = stats["topics"].setdefault(answer["topic"], {"graded": 0, "right": 0, "last5": []})
            topic["graded"] += 1
            topic["right"] += int(result == "right")
            topic["last5"] = (topic["last5"] + [[result, hint]])[-5:]
    stats["recent_lessons"] = stats["recent_lessons"][-5:]
    dates = [v["due"] for v in cards(history).values()]
    stats.update(start=start, through=today, due_now=sum(d <= today for d in dates),
                 next_due=min(dates, default=None))
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", help="Explicit lower-case alias shared across checkouts")
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("where", "enable", "disable", "progress", "weekly", "record"):
        actions.add_parser(action)
    due = actions.add_parser("due")
    due.add_argument("--topic", type=slug)
    due.add_argument("--limit", type=int, choices=range(1, 21), default=8)
    actions.add_parser("answer").add_argument("card", type=slug)
    args = parser.parse_args()
    folder = location(args.project)
    today = dt.date.today()
    if args.action in ("where", "enable", "disable"):
        result = settings(folder, args.action)
    elif args.action == "record":
        result = load(folder, json.load(sys.stdin))
    else:
        history = load(folder)
        if args.action == "due":
            result = queue(history, today, args.topic, args.limit)
        elif args.action == "answer":
            item = cards(history).get(args.card)
            require(item, "Unknown card")
            result = {k: item[k] for k in ("a", "source", "due")}
        else:
            result = report(history, today, args.action == "weekly")
    print(json.dumps(result, ensure_ascii=False, default=str, indent=2))


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (OSError, ValueError, sqlite3.Error) as error:
        sys.exit("Journal error: " + str(error))
