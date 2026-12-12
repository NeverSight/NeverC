#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Host-only fail-closed tests; tool shims do not boot or load a module."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


@unittest.skipUnless(os.name == "posix" and shutil.which("gzip"),
                     "requires a POSIX shell and gzip")
class HarnessTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="gki-module-harness-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        binary = self.root / "bin"
        binary.mkdir()
        for name, code in {
            "fake-cc": """
from pathlib import Path
import sys
Path(sys.argv[sys.argv.index('-o')+1]).write_bytes(b'not a real executable')
""",
            "gen_init_cpio": """
from pathlib import Path
import sys
sys.stdin.read()
Path(sys.argv[sys.argv.index('-o')+1]).write_bytes(b'test archive placeholder')
""",
            "timeout": """
import subprocess,sys
sys.exit(subprocess.call(sys.argv[4:]))
""",
            "qemu-system-aarch64": """
from pathlib import Path
import json,os,sys
Path(os.environ['ARGS_FILE']).write_text(json.dumps(sys.argv[1:]))
sys.stdout.buffer.write(os.environ['SERIAL_LOG'].encode())
sys.exit(int(os.environ.get('QEMU_STATUS','0')))
""",
        }.items():
            tool = binary / name
            tool.write_text("#!" + sys.executable + "\n" + code)
            tool.chmod(0o755)
        self.image = self.root / "Image with spaces"
        self.image.write_bytes(b"not a real kernel")
        self.module = self.root / "probe with spaces.ko"
        self.module.write_bytes(b"not a real module")
        self.environment = dict(os.environ, PATH=str(binary) + os.pathsep + os.environ["PATH"],
                                CC=str(binary / "fake-cc"), GEN_INIT_CPIO=str(binary / "gen_init_cpio"),
                                ARGS_FILE=str(self.root / "args.json"))
        # The environment is otherwise inherited, but never inherit an actual
        # QEMU status override from an unrelated host test.
        self.environment.pop("QEMU_STATUS", None)

    @staticmethod
    def log(release="7.3.1-4k", cpus=2):
        return (f"MODULE_AUDIT LOADED\nMODULE_AUDIT UNLOADED\n"
                f"MODULE_AUDIT PASS release={release} arch=aarch64 pagesize=4096 cpus={cpus}\n"
                "reboot: Power down\n")

    def run_check(self, log=None, release="7.3.1-4k", cpus="2", **env):
        environment = dict(self.environment,
                           SERIAL_LOG=self.log() if log is None else log, **env)
        return subprocess.run(
            ["sh", str(HERE / "module-check.sh"), str(self.image), release,
             str(self.module), cpus], env=environment, capture_output=True, text=True)

    def test_exact_markers_lf_or_crlf_and_isolated_guest_arguments(self):
        for log in (self.log(), self.log().replace("\n", "\r\n")):
            result = self.run_check(log)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        arguments = json.loads((self.root / "args.json").read_text())
        self.assertEqual(arguments[arguments.index("-nic") + 1], "none")
        self.assertIn("-nodefaults", arguments)
        self.assertIn("-no-reboot", arguments)
        self.assertEqual(arguments[arguments.index("-kernel") + 1], str(self.image))
        self.assertEqual(arguments[arguments.index("-smp") + 1], "2")
        self.assertNotIn("-drive", arguments)

    def test_missing_or_inexact_guest_markers_are_failures(self):
        good = self.log()
        bad = (
            good.replace("MODULE_AUDIT LOADED\n", ""),
            good.replace("MODULE_AUDIT UNLOADED\n", ""),
            good.replace("reboot: Power down\n", ""),
            self.log(release="7.3.0-4k"),
            self.log(cpus=1),
            good.replace("pagesize=4096", "pagesize=16384"),
            good.replace("MODULE_AUDIT PASS", "prefix MODULE_AUDIT PASS"),
            good.replace("cpus=2\n", "cpus=2extra\n"),
        )
        for log in bad:
            with self.subTest(log=log):
                self.assertEqual(self.run_check(log).returncode, 1)

    def test_panic_or_guest_failure_overrides_success_markers(self):
        for line in ("Kernel panic", "Oops:", "BUG:", "MODULE_AUDIT FAIL load errno=8",
                     "WARNING: CPU:", "KASAN:", "CFI failure"):
            with self.subTest(line=line):
                self.assertEqual(self.run_check(self.log() + line + "\n").returncode, 1)

    def test_nonzero_qemu_exit_including_timeout_never_passes(self):
        for status in (1, 124, 137):
            with self.subTest(status=status):
                self.assertEqual(self.run_check(QEMU_STATUS=str(status)).returncode, 1)

    def test_bad_release_cpu_or_missing_files_fail_before_qemu(self):
        for release in ("", "bad\n7.3.1-4k", "7.3.1-4k\n", "7.3.1-4k option=x", "7.3.1\r"):
            with self.subTest(release=release):
                self.assertEqual(self.run_check(release=release).returncode, 2)
        for cpus in ("0", "3", "all", "1 2"):
            with self.subTest(cpus=cpus):
                self.assertEqual(self.run_check(cpus=cpus).returncode, 2)
        self.assertFalse((self.root / "args.json").exists())
        self.module.unlink()
        self.assertEqual(self.run_check().returncode, 2)
        self.assertFalse((self.root / "args.json").exists())

    def test_missing_arguments_are_usage_errors(self):
        result = subprocess.run(["sh", str(HERE / "module-check.sh")], capture_output=True)
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
