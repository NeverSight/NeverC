#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Unit and synthetic ELF regressions; no kernel access or module loading."""

import copy
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("gki_module_audit", HERE / "audit.py")
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)


def layouts():
    return {
        "module": {
            "size": 128,
            "members": {"name": 0, "init": 64, "exit": 96},
            "member_sizes": {"name": 56, "init": 8, "exit": 8},
        },
        "rw_semaphore": {"size": 32},
        "mm_struct": {
            "size": 64, "members": {"mmap_lock": 16},
            "member_sizes": {"mmap_lock": 32},
        },
        "signal_struct": {
            "size": 64, "members": {"thread_head": 16},
            "member_sizes": {"thread_head": 16},
        },
        "inode": {"size": 64},
    }


class LayoutTests(unittest.TestCase):
    def test_identical_observations_are_not_a_certificate(self):
        result = audit.compare_layouts(layouts(), layouts())
        self.assertEqual(result["decision"], "no-change-in-observed-fields")
        self.assertEqual(result["loader_changes"], {})

    def test_module_size_or_entry_move_requires_separate_compile_abi(self):
        for key in ("size", "name", "name_width", "init", "exit"):
            with self.subTest(key=key):
                after = layouts()
                module = after["module"]
                if key == "size":
                    module["size"] += 8
                elif key == "name_width":
                    module["member_sizes"]["name"] -= 8
                else:
                    module["members"][key] += 8
                result = audit.compare_layouts(layouts(), after)
                self.assertEqual(result["decision"], "separate-compile-abi-required")
                self.assertIn(key, result["loader_changes"])

    def test_appended_signal_field_does_not_mean_anchor_moved(self):
        after = layouts()
        after["signal_struct"]["size"] += 8
        result = audit.compare_layouts(layouts(), after)
        self.assertEqual(result["decision"], "runtime-evidence-update-required")
        self.assertEqual(set(result["observed_changes"]), {"signal_struct.sizeof"})

    def test_mmap_lock_width_change_detected_even_if_mm_size_unchanged(self):
        after = layouts()
        after["mm_struct"]["member_sizes"]["mmap_lock"] += 8
        after["rw_semaphore"]["size"] += 8
        result = audit.compare_layouts(layouts(), after)
        self.assertIn("mm_struct.mmap_lock.width", result["observed_changes"])
        self.assertNotIn("mm_struct.sizeof", result["observed_changes"])

    def test_missing_or_invalid_evidence_never_passes(self):
        cases = []
        for name, fields in audit.REQUIRED.items():
            bad = layouts()
            del bad[name]
            cases.append(bad)
            for field in fields:
                for category in ("members", "member_sizes"):
                    bad = layouts()
                    del bad[name][category][field]
                    cases.append(bad)
        for bad_value in (None, True, -1, 0, "128"):
            bad = layouts()
            bad["module"]["size"] = bad_value
            cases.append(bad)
        for offset, width in ((-1, 8), (120, 16), (64, 4), (True, 8)):
            bad = layouts()
            bad["module"]["members"]["init"] = offset
            bad["module"]["member_sizes"]["init"] = width
            cases.append(bad)
        for bad in cases:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                audit.compare_layouts(bad, bad)

    def test_equal_loader_bytes_still_do_not_certify_a_module(self):
        native = {"size": 128, "init": 64, "exit": 96}
        result = audit.module_target_check(native, layouts())
        self.assertEqual(result["decision"], "not-certified")
        changed = copy.deepcopy(native)
        changed["size"] = 120
        self.assertEqual(audit.module_target_check(changed, layouts())["decision"],
                         "incompatible-loader-abi")


class ElfTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.compiler = shutil.which("clang")
        if not cls.compiler:
            raise unittest.SkipTest("clang with AArch64 target required for ELF tests")
        cls.tmp = tempfile.TemporaryDirectory(prefix="gki-audit-tests-")
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.root = Path(cls.tmp.name)
        # Synthetic C types, deliberately not a Linux ABI or real SDK fixture.
        for label, extra in (("old", ""), ("new", "char extra[16];")):
            source = cls.root / (label + ".c")
            source.write_text("""
struct module { char name[56]; char pad[8]; void (*init)(void);
                char arch[24]; EXTRA void (*exit)(void); char tail[24]; };
struct rw_semaphore { char bytes[32]; };
struct mm_struct { char pad[16]; struct rw_semaphore mmap_lock; char tail[16]; };
struct signal_struct { char pad[16]; char thread_head[16]; char tail[32]; };
struct inode { char bytes[64]; };
struct module m;
struct rw_semaphore r;
struct mm_struct mm;
struct signal_struct s;
struct inode i;
""".replace("EXTRA", extra))
            command = [cls.compiler, "--target=aarch64-none-elf", "-g",
                       "-gdwarf-4", "-fstandalone-debug", "-c", str(source),
                       "-o", str(cls.root / (label + ".o"))]
            subprocess.run(command, check=True, capture_output=True)
        cls.module = cls.assemble("valid")

    @classmethod
    def assemble(cls, name, *, metadata='vermagic=synthetic-test',
                 relocation="init_module", flags="aw", duplicate=False,
                 elf_target="aarch64-none-elf", addend=""):
        source = cls.root / (name + ".s")
        content = """
.section .text,"ax"
.globl init_module
init_module:
 ret
.globl cleanup_module
cleanup_module:
 ret
.section .gnu.linkonce.this_module,"FLAGS"
 .zero 64
 .quad RELOCATIONADDEND
 .zero 24
 .quad cleanup_module
 .zero 24
.section .modinfo,"a"
 .asciz "METADATA"
""".replace("FLAGS", flags).replace("RELOCATION", relocation).replace(
            "ADDEND", addend).replace("METADATA", metadata)
        if duplicate:
            content += ' .asciz "vermagic=duplicate"\n'
        source.write_text(content)
        target = cls.root / (name + ".o")
        subprocess.run([cls.compiler, "--target=" + elf_target, "-c", str(source),
                        "-o", str(target)], check=True, capture_output=True)
        return target

    def test_real_dwarf_extraction_and_changed_compile_abi(self):
        before, evidence = audit.read_layouts(self.root / "old.o")
        after, _ = audit.read_layouts(self.root / "new.o")
        self.assertEqual(evidence["type"], "ET_REL")
        self.assertEqual(before["module"]["size"], 128)
        self.assertEqual(after["module"]["size"], 144)
        result = audit.compare_layouts(before, after)
        self.assertEqual(set(result["loader_changes"]), {"size", "exit"})

    def test_real_module_relocations(self):
        module = audit.inspect_module(self.module)
        self.assertEqual((module["size"], module["init"], module["exit"]), (128, 64, 96))
        self.assertEqual(module["vermagic"], "synthetic-test")
        before, _ = audit.read_layouts(self.root / "old.o")
        after, _ = audit.read_layouts(self.root / "new.o")
        self.assertEqual(audit.module_target_check(module, before)["decision"], "not-certified")
        self.assertEqual(audit.module_target_check(module, after)["decision"],
                         "incompatible-loader-abi")

    def test_malformed_or_unresolved_entries_are_rejected(self):
        cases = (
            {"relocation": "missing_symbol"}, {"flags": "a"},
            {"metadata": "license=GPL"}, {"duplicate": True}, {"addend": "+8"},
        )
        for index, options in enumerate(cases):
            with self.subTest(options=options), self.assertRaises(ValueError):
                audit.inspect_module(self.assemble(f"bad-{index}", **options))

    def test_non_arm64_and_debugless_objects_are_rejected(self):
        wrong_arch = self.assemble("x64", elf_target="x86_64-none-elf")
        with self.assertRaisesRegex(ValueError, "arm64"):
            audit.inspect_module(wrong_arch)
        with self.assertRaises(ValueError):
            audit.read_layouts(self.module)

    def test_cli_status_and_no_input_mutation(self):
        before_hash = audit.sha256(self.module)
        for label, expected, decision in (
            ("old", 0, "no-change-in-observed-fields"),
            ("new", 1, "separate-compile-abi-required"),
        ):
            process = subprocess.run(
                [sys.executable, "-B", str(HERE / "audit.py"), "--baseline-elf",
                 str(self.root / "old.o"), "--target-elf", str(self.root / (label + ".o")),
                 "--module", str(self.module)], capture_output=True, text=True)
            self.assertEqual(process.returncode, expected, process.stderr)
            report = json.loads(process.stdout)
            self.assertEqual(report["decision"], decision)
            self.assertFalse(report["sdk_certified"])
        self.assertEqual(before_hash, audit.sha256(self.module))
        process = subprocess.run(
            [sys.executable, "-B", str(HERE / "audit.py"), "--baseline-elf",
             str(self.module), "--target-elf", str(self.root / "old.o")],
            capture_output=True, text=True)
        self.assertEqual(process.returncode, 2, process.stderr)
        self.assertFalse(process.stdout)


if __name__ == "__main__":
    unittest.main()
