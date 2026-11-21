import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

import challenge
import tc


class ContractTests(unittest.TestCase):
    def test_frozen_challenge(self):
        result = challenge.run()
        self.assertEqual(len(result["cases"]), 15)
        self.assertTrue(result["passed"], result)

    def test_decisions_and_boundaries(self):
        record = tc.assess(tc.ROOT / "nb.json", tc.REFERENCE / "result-001",
                           tc.REFERENCE / "qualification-001/qualify",
                           [12., 15.4375, 15.5, 15.53125, 16.])
        self.assertEqual([row["status"] for row in record["decisions"]],
                         ["above", "unresolved", "unresolved", "unresolved", "below"])
        self.assertEqual(record["status"], "checked-operational-bracket")
        json.dumps(record, allow_nan=False)

    def test_cli_legacy_manifest_refuses_without_launch(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "old.json"
            manifest.write_text('{"schema_version": 0}')
            output = Path(directory) / "must-not-exist"
            completed = subprocess.run([sys.executable, str(tc.ROOT / "tc.py"), "run",
                "--manifest", str(manifest), "--output", str(output), "--threshold", "12",
                "--julia", "/nonexistent", "--depot", "/nonexistent"],
                capture_output=True, text=True)
            self.assertEqual(completed.returncode, 2)
            self.assertEqual(json.loads(completed.stdout)["status"], "refused")
            self.assertFalse(output.exists())

    def test_boolean_schema_is_not_version_one(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            data = json.loads((tc.ROOT / "nb.json").read_text())
            data["schema_version"] = True
            path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "schema_version"):
                tc.validate(path)

    def test_outer_receipt_required_and_joined(self):
        for mode in ("missing", "failed", "stale-source", "changed-arm"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                output = Path(directory) / "result"
                shutil.copytree(tc.REFERENCE / "result-001", output)
                path = output / "RESULT.json"
                receipt = json.loads(path.read_text())
                if mode == "missing":
                    path.unlink()
                else:
                    if mode == "failed": receipt["accepted"] = False
                    if mode == "stale-source": receipt["sources"] = {}
                    if mode == "changed-arm": receipt["arms"][0]["wall_seconds"] = -1
                    path.write_text(json.dumps(receipt))
                with self.assertRaises((ValueError, OSError)):
                    tc.assess(tc.ROOT / "nb.json", output,
                              tc.REFERENCE / "qualification-001/qualify", [12.])

    def test_cancel_forwards_and_waits_for_cleanup(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            worker = folder / "worker.py"
            worker.write_text("import signal,time,os\nfrom pathlib import Path\n"
                f"p=Path({str(folder)!r})\n"
                "def stop(s,f):\n (p/'cleaned').write_text('yes')\n raise SystemExit(0)\n"
                "signal.signal(signal.SIGTERM,stop)\n"
                "(p/'ready').write_text(str(os.getpid()))\n"
                "time.sleep(10)\n")
            command = [sys.executable, "-c", "import tc; tc.run_controller(" +
                       repr([sys.executable, str(worker)]) + ")"]
            parent = subprocess.Popen(command, cwd=tc.ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                deadline = time.monotonic() + 5
                while not (folder / "ready").exists():
                    if time.monotonic() >= deadline:
                        self.fail("Fake controller did not start")
                    time.sleep(.01)
                child_pid = int((folder / "ready").read_text())
                parent.send_signal(signal.SIGTERM)
                _, error = parent.communicate(timeout=5)
                self.assertNotEqual(parent.returncode, 0)
                self.assertIn(b"controller cleanup completed", error)
                self.assertEqual((folder / "cleaned").read_text(), "yes")
                with self.assertRaises(ProcessLookupError): os.kill(child_pid, 0)
            finally:
                if parent.poll() is None:
                    parent.kill()
                    parent.wait()

    def test_cancel_during_controller_startup(self):
        child = Mock()
        child.wait.return_value = 0
        previous = signal.getsignal(signal.SIGTERM)

        def start(*args, **kwargs):
            signal.raise_signal(signal.SIGTERM)
            return child

        with patch.object(tc.subprocess, "Popen", side_effect=start):
            with self.assertRaisesRegex(ValueError, "cleanup completed"):
                tc.run_controller(["unused"])
        child.send_signal.assert_called_once_with(signal.SIGTERM)
        child.wait.assert_called_once()
        self.assertIs(signal.getsignal(signal.SIGTERM), previous)


if __name__ == "__main__":
    unittest.main()
