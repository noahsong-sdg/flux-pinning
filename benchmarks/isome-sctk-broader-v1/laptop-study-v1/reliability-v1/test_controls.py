import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import read_results as reader

ROOT=Path(__file__).resolve().parent


class Controls(unittest.TestCase):
    def command(self,folder,body,phase="qualify",qualification=None):
        worker=folder/"fake-julia"
        worker.write_text("#!"+sys.executable+"\n"+body)
        worker.chmod(0o755)
        command=[sys.executable,str(ROOT/"run.py"),phase,"--julia",str(worker),
                 "--depot",str(folder),"--output",str(folder/"output")]
        if qualification: command += ["--qualification",str(qualification)]
        return command

    def test_failed_worker_is_not_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory)
            done=subprocess.run(self.command(folder,"raise SystemExit(3)\n"),capture_output=True)
            self.assertNotEqual(done.returncode,0)
            receipt=json.loads((folder/"output/PROCESS.json").read_text())
            self.assertFalse(receipt["accepted"])
            self.assertEqual(receipt["returncode"],3)

    def test_zero_exit_without_numerical_evidence_is_not_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory)
            done=subprocess.run(self.command(folder,"pass\n"),capture_output=True)
            self.assertNotEqual(done.returncode,0)
            self.assertFalse(json.loads((folder/"output/PROCESS.json").read_text())["accepted"])

    def test_cancel_cleans_owned_worker(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory); ready=folder/"ready"
            body="import os,time\nfrom pathlib import Path\n"+f"Path({str(ready)!r}).write_text(str(os.getpid()))\n"+"time.sleep(10)\n"
            child=subprocess.Popen(self.command(folder,body),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            try:
                deadline=time.monotonic()+5
                while not ready.exists():
                    if time.monotonic()>deadline: self.fail("Worker startup deadline")
                    time.sleep(.01)
                pid=int(ready.read_text())
                child.send_signal(signal.SIGTERM)
                child.communicate(timeout=5)
                receipt=json.loads((folder/"output/PROCESS.json").read_text())
                self.assertFalse(receipt["accepted"])
                with self.assertRaises(ProcessLookupError): os.kill(pid,0)
            finally:
                if child.poll() is None:
                    child.kill();child.wait()

    def test_stale_qualification_refused_before_material_launch(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory); qualified=folder/"old";qualified.mkdir()
            (qualified/"PROCESS.json").write_text(json.dumps({"accepted":True,"sources":json.loads((ROOT/"SOURCES.json").read_text())}))
            (qualified/"QUALIFIED.toml").write_text("accepted = true\n")
            done=subprocess.run(self.command(folder,"pass\n","material",qualified),capture_output=True)
            self.assertNotEqual(done.returncode,0)
            self.assertFalse((folder/"output").exists())

    def test_incomplete_derivative_evidence_refused(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(reader,"runtime"):
            folder=Path(directory)
            (folder/"QUALIFIED.toml").write_text("accepted = true\nderivative_cases = []\n")
            with self.assertRaisesRegex(ValueError,"Missing derivative"):
                reader.qualification(folder)


if __name__=="__main__": unittest.main()
