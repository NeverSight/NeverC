#!/usr/bin/env python3
"""Synchronize the x64 UD0 pseudo with its three immediate fetch operands."""
import argparse
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "context", Path(__file__).with_name("x86_context_tables.py"))
context = importlib.util.module_from_spec(spec)
spec.loader.exec_module(context)
tables = context.TABLES
instructions = (("UD0_ENCODING", "WRITE_SYSREG64", None, None),)


def synchronize():
    path = tables.TARGET / "X86GenInstrInfo.inc"
    text, operand, types = context.MPX.operands(path.read_text(), ("i32imm", "i64imm", "i64imm"))
    fields = tables.descriptor(text, "UBSAN_UD1")
    fields[1] = "3"
    fields[8] = str(operand)
    flags = ("Pseudo", "Trap", "Terminator", "Barrier", "UnmodeledSideEffects")
    fields[9] = "0" + "".join(f"|(1ULL<<MCID::{flag})" for flag in flags) + ", 0x0ULL"
    text = tables.synchronize_instructions(text, instructions, {}, {"UD0_ENCODING": fields},
                                           {"UD0_ENCODING": types})
    outputs = {path: text}
    for name in ("X86GenAsmWriter.inc", "X86GenAsmWriter1.inc"):
        path = tables.TARGET / name
        outputs[path] = tables.synchronize_writer(path.read_text(), tables.enums(text), instructions)
    return outputs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for path, text in synchronize().items():
        if text == path.read_text():
            continue
        if not args.write:
            parser.exit(1, "UD0 tables are stale; run with --write\n")
        path.write_text(text)
