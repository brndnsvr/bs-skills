import json
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

WATCH = Path(__file__).resolve().parents[1] / "scripts" / "watch.py"


class WatchTests(unittest.TestCase):
    def setUp(self) -> None:
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        directory = Path(scratch.name).resolve()
        self.db = directory / "watch.db"
        self.evidence = directory / "sample.txt"
        self.sequence = 0

    def run_cli(self, *args: str | int | Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(WATCH), str(self.db), *map(str, args)],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )

    def ok(self, *args: str | int | Path) -> dict[str, Any]:
        proc = self.run_cli(*args)
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
        return json.loads(proc.stdout)

    def reject(self, *args: str | int | Path) -> None:
        proc = self.run_cli(*args)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)

    def proof(self, filename: str, content: str) -> Path:
        path = self.evidence.with_name(filename)
        path.write_text(content, encoding="utf-8")
        return path

    def sample(self, result: str, evidence: Path | None = None) -> dict[str, Any]:
        self.sequence += 1
        if not evidence:
            self.evidence = self.proof(
                f"sample-{self.sequence}.txt", f"{result} run {self.sequence}\n"
            )
            evidence = self.evidence
        sample = self.ok("record", result, evidence)["latest"]
        self.assertIs(type(sample["id"]), int)
        self.assertEqual(sample["result"], result)
        return sample

    def test_missing_database_and_duplicate_init(self) -> None:
        self.reject("status")
        self.reject("arm")
        self.reject("record", "pass", self.evidence)
        self.reject("reserve", "heal", 1, "candidate")
        self.reject("finish", 1, "pass", self.evidence)
        self.assertFalse(self.db.exists())

        state = self.ok("init", "sample-target")
        self.assertEqual(state["target"], "sample-target")
        self.assertEqual(state["allowance"], "off")
        for key in ("latest", "last_good", "pending"):
            self.assertIsNone(state[key])
        self.reject("init", "another-target", "--allow-one")
        self.assertEqual(self.ok("status"), state)

    def test_only_latest_failure_is_eligible_and_pass_survives(self) -> None:
        self.ok("init", "example", "--allow-one")
        good = self.sample("pass")
        self.reject("reserve", "heal", good["id"], "healthy")
        failed = self.sample("fail")
        unknown = self.sample("unknown")
        self.reject("reserve", "heal", unknown["id"], "unknown")
        self.reject("reserve", "heal", failed["id"], "stale")
        self.reject("reserve", "improve", failed["id"], "stale")

        status = self.ok("status")
        self.assertEqual(status["latest"], unknown)
        self.assertEqual(status["last_good"], good)
        self.assertEqual(status["allowance"], "open")
        self.assertIsNone(status["pending"])

    def test_evidence_and_matching_reservation_are_required(self) -> None:
        self.ok("init", "example")
        missing = self.evidence.with_name("missing.txt")
        blank = self.proof("blank.txt", " \t\n")
        empty = self.proof("empty.txt", "")
        after = self.proof("after.txt", "the repaired check passed\n")
        for path in (missing, blank, empty):
            with self.subTest(path=path.name):
                self.reject("record", "fail", path)
        self.assertIsNone(self.ok("status")["latest"])
        self.reject("finish", 1, "pass", after)

        failed = self.sample("fail")
        reserved = self.ok("reserve", "heal", failed["id"], "candidate")
        pending_id = reserved["pending"]["id"]
        self.reject("finish", pending_id + 1, "pass", after)
        for path in (missing, blank, empty):
            with self.subTest(path=path.name):
                self.reject("finish", pending_id, "pass", path)
        self.reject("finish", pending_id, "pass", self.evidence)
        self.reject("finish", pending_id, "fail", self.evidence)
        baseline = self.evidence.read_bytes()
        copy = self.evidence.with_name("copy.txt")
        copy.write_bytes(baseline)
        self.reject("finish", pending_id, "pass", copy)
        self.evidence.write_bytes(after.read_bytes())
        try:
            self.reject("finish", pending_id, "pass", self.evidence)
            self.reject("finish", pending_id, "pass", after)
        finally:
            self.evidence.write_bytes(baseline)

        self.assertEqual(self.ok("status"), reserved)
        finished = self.ok("finish", pending_id, "pass", after)
        self.assertIsNone(finished["pending"])
        self.reject("finish", pending_id, "pass", after)

    def test_old_good_evidence_cannot_clear_an_incident(self) -> None:
        self.ok("init", "example", "--allow-one")
        good = self.sample("pass")
        old = Path(good["evidence"])
        failed = self.sample("fail")
        action = self.ok("reserve", "heal", failed["id"], "restore")["pending"]
        duplicate = self.proof("renamed.txt", old.read_text(encoding="utf-8"))
        for path in (old, duplicate):
            self.reject("finish", action["id"], "pass", path)
            self.reject("record", "pass", path)
        self.sample("unknown")
        pending = self.ok("status")["pending"]
        self.assertEqual(pending["before"], failed)
        self.assertIsNone(pending["after"])
        proof = self.proof("verified.txt", "fresh full check passed after recovery")
        after = self.ok("finish", action["id"], "pass", proof)["latest"]
        self.sample("fail")
        status = self.ok("status")
        self.assertEqual(status["last_heal"]["before"], failed)
        self.assertEqual(status["last_heal"]["after"], after)

    def test_heal_remains_capped_until_a_fresh_pass(self) -> None:
        self.ok("init", "example", "--allow-one")
        failed = self.sample("fail")
        reserved = self.ok("reserve", "heal", failed["id"], "first")
        self.assertEqual(reserved["allowance"], "open")
        self.assertEqual(reserved["pending"]["kind"], "heal")
        self.assertEqual(reserved["pending"]["slug"], "first")

        failed = self.sample("fail")
        self.assertEqual(self.ok("status")["pending"], reserved["pending"])
        self.reject("reserve", "improve", failed["id"], "while-pending")
        self.sample("pass", self.proof("interim.txt", "the interim check passed\n"))
        failed_proof = self.proof("healed.txt", "the repair did not resolve the fault\n")
        self.ok("finish", reserved["pending"]["id"], "fail", failed_proof)
        failed = self.sample("fail")
        self.reject("reserve", "heal", failed["id"], "before-recovery")
        self.sample("unknown")
        failed = self.sample("fail")
        self.reject("reserve", "heal", failed["id"], "second")

        self.sample("pass")
        failed = self.sample("fail")
        after_recovery = self.ok("reserve", "heal", failed["id"], "third")
        self.assertEqual(after_recovery["pending"]["slug"], "third")
        self.assertEqual(after_recovery["allowance"], "open")

    def test_arm_enables_one_improvement_and_pass_spends_allowance(self) -> None:
        self.ok("init", "example")
        failed = self.sample("fail")
        self.reject("reserve", "improve", failed["id"], "candidate")
        self.assertEqual(self.ok("status")["allowance"], "off")
        armed = self.ok("arm")
        self.assertEqual(armed["allowance"], "open")
        self.assertEqual(armed["latest"], failed)
        self.reject("arm")

        opened = self.ok("reserve", "improve", failed["id"], "candidate")
        after = self.proof("improved.txt", "the check passed after improvement\n")
        finished = self.ok("finish", opened["pending"]["id"], "pass", after)
        self.assertIsNone(finished["pending"])
        self.assertEqual(finished["allowance"], "spent")
        self.assertEqual(finished["latest"]["result"], "pass")
        self.assertEqual(finished["last_good"], finished["latest"])
        self.reject("arm")
        self.assertEqual(self.ok("status"), finished)

    def test_competing_improvements_have_one_winner_and_revert_spends_allowance(
        self,
    ) -> None:
        self.ok("init", "example", "--allow-one")
        failed = self.sample("fail")
        with ThreadPoolExecutor(max_workers=2) as pool:
            candidates = {
                pool.submit(self.run_cli, "reserve", "improve", failed["id"], slug): slug
                for slug in ("first", "second")
            }
            winners = [
                (slug, json.loads(proc.stdout))
                for future, slug in candidates.items()
                if (proc := future.result()).returncode == 0
            ]
        self.assertEqual(len(winners), 1)
        slug, reserved = winners[0]
        self.assertEqual(reserved["allowance"], "spent")
        self.assertEqual(reserved["pending"]["kind"], "improve")
        self.assertEqual(reserved["pending"]["slug"], slug)
        self.assertEqual(self.ok("status"), reserved)

        after = self.proof("rollback.txt", "rollback verified; baseline fault remains\n")
        finished = self.ok("finish", reserved["pending"]["id"], "reverted", after)
        self.assertIsNone(finished["pending"])
        self.assertEqual(finished["allowance"], "spent")
        self.sample("pass")
        failed = self.sample("fail")
        self.reject("reserve", "improve", failed["id"], "later")
        self.assertEqual(self.ok("status")["improvement"]["after"], finished["latest"])


if __name__ == "__main__":
    unittest.main()
