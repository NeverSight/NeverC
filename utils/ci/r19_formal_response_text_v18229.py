"""Losslessly compact large stage-1 response JSONs within the bounded text transport."""

import argparse
import base64
import binascii
from contextlib import contextmanager
from copy import copy
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import zlib

import r19_formal_component_reference_v13192 as component
from r19_formal_sdk_block_transport_v10888 import inventory, SHA256_HEX
from r19_formal_sdk_bundle_v10902 import checked_file, FORMAL, CONTEXT, INDEX, path_within

LOGS = component.original.archive
ENTRY = "r19_formal_response_text_v18229.py"
MANIFEST = f"{FORMAL}/compressed-formal-responses-v1.json"
MINIMUM = 32 * 1024
MEMBER_LIMIT = LOGS.MEMBER_LIMIT
PHYSICAL_LIMIT = LOGS.INVENTORY_LIMIT
EXTRA_LIMIT = LOGS.EXTRA_LIMIT
MANIFEST_LIMIT = 1024 * 1024


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_inventory(entries):
    require(sum(entry.file_size for entry in entries) <= PHYSICAL_LIMIT + EXTRA_LIMIT,
            "Expanded runtime text inventory exceeds the combined archive/restore limit.")


def encode(data):
    return b'"' + base64.b64encode(zlib.compress(data, level=6)) + b'"\n'


def decode(body, size, digest):
    require(type(size) is int and MINIMUM <= size <= MEMBER_LIMIT and 0 < len(body) < size,
            "Invalid encoded response size.")
    require(body.startswith(b'"') and body.endswith(b'"\n'), "Invalid encoded response envelope.")
    decoder = zlib.decompressobj()
    try:
        raw = decoder.decompress(base64.b64decode(body[1:-2], validate=True), size + 1)
    except (binascii.Error, zlib.error) as error:
        raise ValueError("Invalid encoded response stream.") from error
    require(len(raw) == size and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
            "Decoded response size or stream boundary differs from manifest.")
    require(sha256(raw).hexdigest() == digest, "Decoded response digest differs from manifest.")
    return raw


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate response manifest key.")
    return result


def compact(root, count):
    root = root.resolve()
    formal = root / FORMAL
    report = checked_file(formal, "results.json", MEMBER_LIMIT)
    manifest = {}
    for name in inventory(report, count):
        path = path_within(formal, name)
        if path.stat().st_size < MINIMUM:
            continue
        original = checked_file(formal, name, MEMBER_LIMIT)
        packed = encode(original)
        if len(packed) >= len(original):
            continue
        digest = sha256(original).hexdigest()
        require(decode(packed, len(original), digest) == original, "Response round trip changed the bytes.")
        # The preceding SDK packer hardlinks unchanged files. Never write through that link.
        with TemporaryDirectory(prefix=".formal-response-codec-", dir=path.parent) as folder:
            temp = Path(folder) / path.name
            temp.write_bytes(packed)
            os.replace(temp, path)
        manifest[name] = [len(original), digest]
    data = (json.dumps(dict(version=1, report_sha256=sha256(report).hexdigest(), responses=manifest),
                       separators=(",", ":"), sort_keys=True) + "\n").encode()
    require(len(data) <= MANIFEST_LIMIT, "Oversized response manifest.")
    with (root / MANIFEST).open("xb") as out:
        out.write(data)
    return len(manifest)


def pack(formal, bootstrap, output, count):
    formal, bootstrap, output = (p.resolve() for p in (formal, bootstrap, output))
    expanded = sum(path.stat().st_size for root in (formal, bootstrap) for path in root.rglob("*")
                   if path.is_file() and path != bootstrap / component.original.COMPONENT)
    # The removed source report remains independently digest-bound through its reference.
    require(expanded <= PHYSICAL_LIMIT + EXTRA_LIMIT, "Formal text exceeds the bounded logical inventory.")
    old_stage = LOGS.stage

    def stage(*args):
        old_stage(*args)
        encoded = compact(args[2], count)
        print(json.dumps(dict(lossless_response_members=encoded)), flush=True)

    LOGS.stage = stage
    try:
        component.pack(formal, bootstrap, output, count)
    finally:
        LOGS.stage = old_stage


class ResponseArchive:
    def __init__(self, original, count):
        self.original = original
        self.physical = {entry.filename: entry for entry in original.infolist()}
        require(len(self.physical) == len(original.infolist()), "Duplicate physical evidence entry.")
        manifest = self.physical[MANIFEST]
        require(0 < manifest.file_size <= MANIFEST_LIMIT, "Invalid response manifest size.")
        plan = json.loads(original.read(manifest), object_pairs_hook=unique_object)
        require(isinstance(plan, dict) and plan.keys() == {"version", "report_sha256", "responses"}
                and type(plan["version"]) is int and plan["version"] == 1, "Unknown response manifest schema.")
        report = original.read(f"{FORMAL}/results.json")
        require(sha256(report).hexdigest() == plan["report_sha256"], "Response manifest belongs to a different result.")
        expect = inventory(report, count)
        context = json.loads(original.read(f"{FORMAL}/{CONTEXT}/{INDEX}"))
        self.logical = {name: entry for name, entry in self.physical.items() if name != MANIFEST}
        require(isinstance(plan["responses"], dict) and plan["responses"].keys() <= expect.keys(),
                "The archive encodes an unexpected response member.")
        self.restore = {}
        for name, value in plan["responses"].items():
            require(isinstance(value, list) and len(value) == 2, "Invalid response manifest row.")
            size, digest = value
            require(type(size) is int and isinstance(digest, str) and SHA256_HEX.fullmatch(digest),
                    "Invalid response manifest identity.")
            shared = context["responses"].get(name)
            omitted = context["blocks"][shared[1]] if shared else 0
            path = f"{FORMAL}/{name}"
            physical = self.physical[path]
            require(size + omitted == expect[name]["bytes"] and MINIMUM <= size <= MEMBER_LIMIT
                    and not physical.is_dir() and 0 < physical.file_size < size,
                    "Encoded size does not match the exact response inventory.")
            logical = copy(physical)
            logical.file_size = size
            self.logical[path] = logical
            self.restore[path] = size, digest
        verify_inventory(self.infolist())

    def infolist(self):
        return list(self.logical.values())

    def read(self, item):
        name = item if isinstance(item, str) else item.filename
        require(name in self.logical, "Unexpected response archive member.")
        raw = self.original.read(self.physical[name])
        return decode(raw, *self.restore[name]) if name in self.restore else raw


def install(net, count):
    """Keep the existing SDK block, build-log, and authenticated file checks."""
    from r19_formal_sdk_bundle_workflow_v10904 import FormalArchive

    checked = net["checked_zip"]

    @contextmanager
    def read(archive):
        with checked(archive) as physical:
            responses = ResponseArchive(physical, count)
            sdk = FormalArchive(responses, count)
            logical = LOGS.BuildLogArchive(responses, sdk)
            verify_inventory(logical.infolist())
            yield logical

    net["checked_zip"] = read


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("formal", type=Path)
    parser.add_argument("bootstrap", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("count", type=int)
    args = parser.parse_args()
    pack(args.formal, args.bootstrap, args.output, args.count)
