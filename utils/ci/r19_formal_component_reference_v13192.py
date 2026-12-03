"""Pack the reference to a source report without loading it as a formal ZIP member."""

import argparse
from hashlib import file_digest
import json
from pathlib import Path

import r19_formal_component_reference_v11636 as original
from r19_formal_sdk_bundle_v10902 import checked_file, path_within


ENTRY = "r19_formal_component_reference_v13192.py"
verify_reference = original.verify_reference


def retain_reference(root):
    root = root.resolve()
    bootstrap = root / original.BOOTSTRAP
    component = path_within(bootstrap, original.COMPONENT)
    assert component.is_file() and component.stat().st_size > 0
    provenance = json.loads(checked_file(bootstrap, original.PROVENANCE, original.archive.MEMBER_LIMIT))
    report = json.loads(checked_file(root / original.FORMAL, "results.json", original.archive.MEMBER_LIMIT))
    consumed = original.reference(provenance, report)
    with component.open("rb") as source:
        assert file_digest(source, "sha256").hexdigest() == consumed["component_report_sha256"]
    with (bootstrap / original.REFERENCE).open("x", encoding="utf-8") as output:
        json.dump(consumed, output, sort_keys=True, separators=(",", ":"))
        output.write("\n")
    # The independent source artifact retains these bytes.
    component.unlink()


def pack(formal, bootstrap, output, count):
    prior = original.archive.stage

    def stage(source, key, destination, total):
        prior(source, key, destination, total)
        retain_reference(destination)

    original.archive.stage = stage
    try:
        original.archive.pack(formal, bootstrap, output, count)
    finally:
        original.archive.stage = prior


def attach(append, base_append, workflow, count, job):
    import yaml
    from r19_bitset_zero_whole_policy_draft_v5642 import once

    previous, files, jobs = original.attach(append, base_append, workflow, count, job)
    revised = once(previous, f'python3 "utils/ci/{original.ENTRY}"', f'python3 "utils/ci/{ENTRY}"')
    changed = yaml.safe_load(revised)["jobs"]
    assert len(changed) == 56 and changed.keys() == jobs.keys()
    assert {name for name in jobs if changed[name] != jobs[name]} == {job}
    return revised, {**files, ENTRY: Path(__file__).read_bytes()}, changed


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("formal", type=Path)
    parser.add_argument("bootstrap", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("count", type=int)
    args = parser.parse_args()
    pack(args.formal, args.bootstrap, args.output, args.count)
