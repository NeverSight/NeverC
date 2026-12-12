#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Read-only ABI preflight for ordinary arm64 Linux modules, not SDK approval."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

from elftools.common.exceptions import ELFError
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parents[2]
EXTRACTOR = ROOT / "runtime/android/kernel/tools/extract-btf-layouts.py"
REQUIRED = {
    "module": ("name", "init", "exit"),
    "rw_semaphore": (),
    "mm_struct": ("mmap_lock",),
    "signal_struct": ("thread_head",),
    "inode": (),
}
LOADER_KEYS = ("size", "name", "name_width", "init", "exit")


def validate_layouts(layouts):
    """Require complete byte evidence; absent fields must never compare equal."""
    for name, fields in REQUIRED.items():
        layout = layouts.get(name, {})
        size = layout.get("size")
        if type(size) is not int or size <= 0:
            raise ValueError(f"{name}: missing or invalid structure size")
        for field in fields:
            offset = layout.get("members", {}).get(field)
            width = layout.get("member_sizes", {}).get(field)
            if (type(offset) is not int or type(width) is not int or
                    offset < 0 or width <= 0 or offset + width > size):
                raise ValueError(f"{name}.{field}: missing or invalid byte evidence")
        if name == "module":
            for field in ("init", "exit"):
                if layout["member_sizes"][field] != 8:
                    raise ValueError(f"module.{field}: expected an arm64 pointer")
    return layouts


def loader_contract(layouts):
    module = layouts["module"]
    return {
        "size": module["size"],
        "name": module["members"]["name"],
        "name_width": module["member_sizes"]["name"],
        "init": module["members"]["init"],
        "exit": module["members"]["exit"],
    }


def compare_layouts(baseline, target):
    validate_layouts(baseline)
    validate_layouts(target)
    before, after = loader_contract(baseline), loader_contract(target)
    loader_changes = {
        key: {"baseline": before[key], "target": after[key]}
        for key in LOADER_KEYS if before[key] != after[key]
    }
    observed = {}
    for name, fields in REQUIRED.items():
        a, b = baseline[name], target[name]
        if a["size"] != b["size"]:
            observed[f"{name}.sizeof"] = {
                "baseline": a["size"], "target": b["size"]}
        for field in fields:
            for category, label in (("members", "offset"), ("member_sizes", "width")):
                old, new = a[category][field], b[category][field]
                if old != new:
                    observed[f"{name}.{field}.{label}"] = {
                        "baseline": old, "target": new}
    # Equal observations are not a proof about other fields, call ABIs, KCFI,
    # vermagic, MODVERSIONS, signatures or any runtime API.
    decision = ("separate-compile-abi-required" if loader_changes else
                "runtime-evidence-update-required" if observed else
                "no-change-in-observed-fields")
    return {"decision": decision, "loader_changes": loader_changes,
            "observed_changes": observed}


def elf_identity(elf, allowed_types):
    if (elf["e_machine"] != "EM_AARCH64" or elf.elfclass != 64 or
            not elf.little_endian or elf["e_type"] not in allowed_types):
        raise ValueError("expected a little-endian arm64 ELF of the requested type")
    return {"machine": elf["e_machine"], "type": elf["e_type"], "bits": elf.elfclass}


def sha256(path):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256")
    return digest.hexdigest()


def read_layouts(path):
    with path.open("rb") as stream:
        identity = elf_identity(ELFFile(stream), ("ET_EXEC", "ET_REL"))
    spec = importlib.util.spec_from_file_location("gki_audit_extract", EXTRACTOR)
    extractor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(extractor)
    layouts = validate_layouts(extractor.extract_layouts(str(path), REQUIRED))
    return layouts, {"path": str(path.resolve()), "sha256": sha256(path), **identity}


def inspect_module(path):
    """Inspect, but never patch, the section consumed by the kernel loader."""
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        identity = elf_identity(elf, ("ET_REL",))
        sections = list(elf.iter_sections())
        matches = [(i, s) for i, s in enumerate(sections)
                   if s.name == ".gnu.linkonce.this_module"]
        if len(matches) != 1:
            raise ValueError("module needs exactly one .gnu.linkonce.this_module")
        index, section = matches[0]
        if (section["sh_type"] != "SHT_PROGBITS" or
                section["sh_flags"] & 3 != 3 or section["sh_size"] <= 0):
            raise ValueError("module structure must have allocated writable bytes")
        modinfo = [s for s in sections if s.name == ".modinfo"]
        if len(modinfo) != 1:
            raise ValueError("module needs exactly one .modinfo")
        data = modinfo[0].data()
        if not data.endswith(b"\0"):
            raise ValueError("unterminated module metadata")
        vermagics = [s[len(b"vermagic="):].decode("ascii")
                     for s in data.split(b"\0") if s.startswith(b"vermagic=")]
        if len(vermagics) != 1 or not vermagics[0]:
            raise ValueError("module needs exactly one nonempty vermagic")
        found = {"init_module": [], "cleanup_module": []}
        for relocation in sections:
            if (relocation["sh_type"] != "SHT_RELA" or
                    relocation["sh_info"] != index):
                continue
            symbols = elf.get_section(relocation["sh_link"])
            for entry in relocation.iter_relocations():
                symbol = symbols.get_symbol(entry["r_info_sym"])
                if symbol.name not in found:
                    continue
                offset = int(entry["r_offset"])
                if (entry["r_info_type"] != 257 or entry["r_addend"] != 0 or
                        symbol["st_shndx"] == "SHN_UNDEF" or
                        offset < 0 or offset + 8 > section["sh_size"]):
                    raise ValueError("invalid arm64 module entry relocation")
                found[symbol.name].append(offset)
        if any(len(entries) != 1 for entries in found.values()):
            raise ValueError("module needs one init and one exit entry relocation")
        return {"path": str(path.resolve()), "sha256": sha256(path), **identity,
                "vermagic": vermagics[0], "size": int(section["sh_size"]),
                "init": found["init_module"][0], "exit": found["cleanup_module"][0]}


def module_target_check(module, target):
    contract = loader_contract(validate_layouts(target))
    mismatches = {key: {"module": module[key], "target": contract[key]}
                  for key in ("size", "init", "exit") if module[key] != contract[key]}
    return {
        "decision": "incompatible-loader-abi" if mismatches else "not-certified",
        "mismatches": mismatches,
        "note": "A matching structure is necessary, not sufficient for module loading.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-elf", type=Path, required=True)
    parser.add_argument("--target-elf", type=Path, required=True)
    parser.add_argument("--module", type=Path)
    args = parser.parse_args(argv)
    try:
        before, old_evidence = read_layouts(args.baseline_elf)
        after, new_evidence = read_layouts(args.target_elf)
        result = compare_layouts(before, after)
        result.update(schema=1, scope="observed arm64 layout and module-loader bytes only",
                      baseline=old_evidence, target=new_evidence, sdk_certified=False)
        incompatible_module = False
        if args.module:
            module = inspect_module(args.module)
            check = module_target_check(module, after)
            result.update(module=module, module_target=check)
            incompatible_module = bool(check["mismatches"])
        print(json.dumps(result, indent=2, sort_keys=True))
        return int(bool(result["observed_changes"]) or incompatible_module)
    except (OSError, ValueError, ELFError, KeyError, IndexError) as error:
        print(f"gki-module-audit: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
