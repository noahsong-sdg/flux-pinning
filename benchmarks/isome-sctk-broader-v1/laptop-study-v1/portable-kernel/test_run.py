import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest

import run


class QualificationTests(unittest.TestCase):
    def test_changed_source_rejects(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'x.f90').write_text('modified')
            (root / 'SOURCE_MANIFEST.json').write_text(json.dumps({
                'sources': {'x.f90': {'sha256': '0' * 64}}, 'license_sha256': '0' * 64}))
            with self.assertRaisesRegex(ValueError, 'Changed source'):
                run.verify_sources(root)

    def test_payload_mismatch_rejects(self):
        with tempfile.TemporaryDirectory() as folder:
            a, b = Path(folder) / 'a', Path(folder) / 'b'
            a.write_bytes(b'a'); b.write_bytes(b'b')
            with self.assertRaisesRegex(ValueError, 'mismatch'):
                run.compare_payloads([a, b])

    def test_failed_command_is_not_success(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            with self.assertRaises(subprocess.CalledProcessError):
                run.bounded([sys.executable, '-c', 'raise SystemExit(3)'], p, os.environ,
                            time.monotonic() + 2, p, p / 'log')

    def test_timeout_cleans_owned_group(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            code = "import os,time;open('pid','w').write(str(os.getpid()));time.sleep(30)"
            with self.assertRaises(TimeoutError):
                run.bounded([sys.executable, '-c', code], p, os.environ,
                            time.monotonic() + .5, p, p / 'log')
            pid = int((p / 'pid').read_text())
            with self.assertRaises(ProcessLookupError):
                os.kill(pid, 0)

    def test_expired_deadline_prevents_launch(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            with self.assertRaises(TimeoutError):
                run.bounded([sys.executable, '-c', "open('launched','w').close()"],
                            p, os.environ, time.monotonic() - 1, p, p / 'log')
            self.assertFalse((p / 'launched').exists())

    def test_disk_threshold_prevents_launch(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            with patch.object(run, 'disk_bytes', return_value=run.DISK_LIMIT):
                with self.assertRaisesRegex(RuntimeError, 'disk threshold'):
                    run.bounded([sys.executable, '-c', 'pass'], p, os.environ,
                                time.monotonic() + 2, p, p / 'log')

    def test_postexit_deadline_is_checked(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            clock = [0]
            def check(deadline, output):
                clock[0] += 1
                if clock[0] >= 3:
                    raise TimeoutError('Postexit deadline')
            with patch.object(run, 'check_limits', side_effect=check):
                with self.assertRaises(TimeoutError):
                    run.bounded([sys.executable, '-c', 'pass'], p, os.environ,
                                time.monotonic() + 5, p, p / 'log')

    def test_exited_leader_does_not_leave_live_descendant(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            run.bounded(['/bin/sh', '-c', 'sleep 30 & echo $! > descendant'],
                        p, os.environ, time.monotonic() + 3, p, p / 'log')
            pid = int((p / 'descendant').read_text())
            for _ in range(20):
                status = subprocess.run(['/bin/ps', '-p', str(pid), '-o', 'stat='],
                                        capture_output=True, text=True).stdout.strip()
                if not status or status.startswith('Z'):
                    break
                time.sleep(.05)
            self.assertTrue(not status or status.startswith('Z'))

    def test_zombie_only_permission_denial_is_explicit(self):
        from unittest.mock import Mock, patch
        child = Mock(pid=12345)
        with patch.object(run.os, 'killpg', side_effect=PermissionError), \
             patch.object(run.subprocess, 'check_output', return_value='12345 Z\n222 S\n'):
            self.assertEqual(run.stop_owned(child), 'permission_denied_but_no_live_group_members')
        child.wait.assert_called_once()

    def test_live_group_permission_denial_rejects(self):
        from unittest.mock import Mock, patch
        child = Mock(pid=12345)
        with patch.object(run.os, 'killpg', side_effect=PermissionError), \
             patch.object(run.subprocess, 'check_output', return_value='12345 S\n'):
            with self.assertRaises(PermissionError):
                run.stop_owned(child)
        child.wait.assert_called_once()

    def test_invalid_cleanup_observation_rejects(self):
        from unittest.mock import Mock, patch
        for observation in ('malformed', subprocess.TimeoutExpired('ps', 2)):
            child = Mock(pid=12345)
            kwargs = {'side_effect': observation} if isinstance(observation, Exception) else {'return_value': observation}
            with patch.object(run.os, 'killpg', side_effect=PermissionError), \
                 patch.object(run.subprocess, 'check_output', **kwargs):
                with self.assertRaises((ValueError, subprocess.TimeoutExpired)):
                    run.stop_owned(child)
            child.wait.assert_called_once()

    def test_cleanup_wait_is_bounded(self):
        from unittest.mock import Mock, patch
        child = Mock(pid=12345)
        child.wait.side_effect = subprocess.TimeoutExpired('child', 2)
        with patch.object(run.os, 'killpg'):
            with self.assertRaises(subprocess.TimeoutExpired):
                run.stop_owned(child)
        child.wait.assert_called_once_with(timeout=2)

    def test_existing_output_rejects_without_changes(self):
        with tempfile.TemporaryDirectory() as folder:
            marker = Path(folder) / 'preserved'
            marker.write_text('old evidence')
            result = subprocess.run([sys.executable, str(run.ROOT / 'run.py'),
                                     '--output', folder], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(marker.read_text(), 'old evidence')
            self.assertFalse((Path(folder) / 'RESULT.json').exists())


if __name__ == '__main__':
    unittest.main()
