"""Record quality checks and serialize recovery and improvement on one owner host."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

SCHEMA = """
CREATE TABLE watch (target TEXT NOT NULL, enabled INTEGER NOT NULL);
CREATE TABLE checks (
    id INTEGER PRIMARY KEY, at TEXT DEFAULT CURRENT_TIMESTAMP,
    result TEXT NOT NULL, evidence TEXT NOT NULL UNIQUE, sha256 TEXT NOT NULL UNIQUE
);
CREATE INDEX checked_results ON checks(result, id);
CREATE TABLE actions (
    id INTEGER PRIMARY KEY REFERENCES checks(id), at TEXT DEFAULT CURRENT_TIMESTAMP,
    kind TEXT NOT NULL, slug TEXT NOT NULL, after_id INTEGER REFERENCES checks(id)
);
CREATE UNIQUE INDEX single_improvement ON actions(kind) WHERE kind = 'improve';
"""
RESULTS = ("pass", "fail", "unknown")


def slug(value: str) -> str:
    if not re.fullmatch("[a-z0-9][a-z0-9._-]{0,95}", value):
        raise argparse.ArgumentTypeError("use a short lowercase identifier")
    return value


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db", type=Path, help="absolute path to the existing local watch")
    commands = parser.add_subparsers(dest="command", required=True)
    setup = commands.add_parser("init", help="create a new watch once")
    setup.add_argument("target", type=slug)
    setup.add_argument("--allow-one", action="store_true")
    commands.add_parser("status", help="inspect without writing")
    commands.add_parser("arm", help="enable the first improvement on an observation-only watch")
    reserve = commands.add_parser("reserve", help="claim a failed check before acting")
    reserve.add_argument("kind", choices=("heal", "improve"))
    reserve.add_argument("id", type=int)
    reserve.add_argument("slug", type=slug)
    record = commands.add_parser("record", help="record a completed observation")
    finish = commands.add_parser("finish", help="close a reservation with fresh readback")
    finish.add_argument("id", type=int)
    for sub in (record, finish):
        options = RESULTS if sub is record else (*RESULTS, "reverted")
        sub.add_argument("result", choices=options)
        sub.add_argument("evidence", type=Path)
    return parser.parse_args()


def digest(path: Path) -> str:
    if not path.is_file() or not 0 < path.stat().st_size <= 1_048_576:
        raise ValueError("supply a 1 B to 1 MiB local evidence summary")
    data = path.read_bytes()
    if not data.strip():
        raise ValueError("empty evidence")
    return hashlib.sha256(data).hexdigest()


def snapshot(db: sqlite3.Connection) -> dict[str, Any]:
    def one(sql: str, *params: object) -> dict[str, Any] | None:
        row = db.execute(sql, params).fetchone()
        return dict(row) if row else None

    def action(sql: str) -> dict[str, Any] | None:
        row = one(sql)
        if row:
            row["before"] = one("SELECT * FROM checks WHERE id=?", row["id"])
            row["after"] = one("SELECT * FROM checks WHERE id=?", row["after_id"])
        return row

    config = one("SELECT * FROM watch")
    if not config:
        raise ValueError("missing watch configuration")
    improvement = action("SELECT * FROM actions WHERE kind='improve'")
    return {
        "target": config["target"],
        "allowance": "spent" if improvement else ("open" if config["enabled"] else "off"),
        "latest": one("SELECT * FROM checks ORDER BY id DESC LIMIT 1"),
        "last_good": one("SELECT * FROM checks WHERE result='pass' ORDER BY id DESC LIMIT 1"),
        "pending": action("SELECT * FROM actions WHERE after_id IS NULL"),
        "last_heal": action("SELECT * FROM actions WHERE kind='heal' ORDER BY id DESC LIMIT 1"),
        "improvement": improvement,
    }


def reserve(db: sqlite3.Connection, args: argparse.Namespace, state: dict[str, Any]) -> None:
    latest = state["latest"]
    if state["pending"]:
        raise ValueError("reconcile the outstanding action first")
    if not latest or latest["id"] != args.id or latest["result"] != "fail":
        raise ValueError("only the latest failed check can be claimed")
    if args.kind == "improve" and state["allowance"] != "open":
        raise ValueError("no improvement available")
    if args.kind == "heal" and (heal := state["last_heal"]):
        if not state["last_good"] or state["last_good"]["id"] < heal["after_id"]:
            raise ValueError("recovery already attempted since the last pass")
    if digest(Path(latest["evidence"])) != latest["sha256"]:
        raise ValueError("baseline evidence changed")
    db.execute(
        "INSERT INTO actions(id,kind,slug) VALUES (?,?,?)",
        (args.id, args.kind, args.slug),
    )


def update(db: sqlite3.Connection, args: argparse.Namespace) -> None:
    state = snapshot(db)
    if args.command == "arm":
        if state["allowance"] != "off":
            raise ValueError("watch already armed or spent")
        db.execute("UPDATE watch SET enabled=1")
    elif args.command == "reserve":
        reserve(db, args, state)
    elif args.command in ("record", "finish"):
        path = args.evidence.resolve(strict=True)
        checksum = digest(path)
        if args.command == "finish":
            if not state["pending"] or state["pending"]["id"] != args.id:
                raise ValueError("reservation mismatch")
            before = state["pending"]["before"]
            if digest(Path(before["evidence"])) != before["sha256"]:
                raise ValueError("baseline evidence changed")
        after = db.execute(
            "INSERT INTO checks(result,evidence,sha256) VALUES (?,?,?)",
            (args.result, str(path), checksum),
        ).lastrowid
        if args.command == "finish":
            db.execute("UPDATE actions SET after_id=? WHERE id=?", (after, args.id))


def main() -> None:
    args = arguments()
    if not args.db.is_absolute():
        raise ValueError("use a stable absolute database path")
    if args.command == "init":
        args.db.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        os.close(os.open(args.db, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    mode = "ro" if args.command == "status" else "rw"
    with closing(sqlite3.connect(f"{args.db.as_uri()}?mode={mode}", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        with db:
            if args.command == "init":
                db.executescript("BEGIN IMMEDIATE;\n" + SCHEMA)
                db.execute("INSERT INTO watch VALUES (?,?)", (args.target, args.allow_one))
            else:
                db.execute("BEGIN" if mode == "ro" else "BEGIN IMMEDIATE")
                update(db, args)
            result = snapshot(db)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except sqlite3.IntegrityError as exc:
        if "checks.evidence" in str(exc) or "checks.sha256" in str(exc):
            raise SystemExit("watch: reused evidence, collect a new check in a fresh file") from exc
        raise SystemExit(f"watch: {exc}") from exc
    except (OSError, ValueError, sqlite3.Error) as exc:
        raise SystemExit(f"watch: {exc}") from exc
