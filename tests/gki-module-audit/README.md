# Ordinary arm64 GKI module migration checks

This is an independent, read-only migration preflight and a **native Linux
module** load/unload regression. It neither uses nor ports NeverC's kernel
runtime. It does not certify the SDK, change profile matching, enable a
`COMPAT` path, update release pins, or test visibility filtering, permission
bypass, protected-memory writes, credentials, or interception.

## Host regressions

Requires Python 3.11+, `pyelftools`, and Clang with an AArch64 target. The ELF
unit tests compile deliberately synthetic types, not a kernel. The shell
harness tests use tool shims and do not boot anything.

```sh
python3 -B tests/gki-module-audit/test_audit.py -v
python3 -B tests/gki-module-audit/test_harness.py -v
```

## Read-only ABI preflight

Compare **binary type evidence**, not unpreprocessed header member indices:

```sh
python3 -B tests/gki-module-audit/audit.py \
  --baseline-elf /build/old/vmlinux \
  --target-elf /build/new/vmlinux \
  --module /build/old/gki_audit_probe.ko > abi-report.json
```

The optional module must be an arm64 ELF relocatable object with real module
metadata and defined init/exit relocations. Input bytes are never modified.
The JSON includes paths, ELF types and SHA-256 digests. In particular, native
header-probe objects are recorded as `ET_REL`, **not** represented as a
finished kernel or a boot test.

The exit status is meaningful:

| Exit | Meaning |
| --- | --- |
| 0 | No change in the observed fields; **not** a compatibility certificate. |
| 1 | Measured layout change, or an optional module with incompatible loader bytes. |
| 2 | Missing, malformed, unsupported or incomplete evidence. |

The audit requires all five selected types. It compares `struct module`
size and name/init/exit slots, lock storage, the `mm_struct.mmap_lock` width,
the `signal_struct.thread_head` anchor, and inode size. A loader-byte change
is reported as `separate-compile-abi-required`. Equal loader bytes alone do
not establish vermagic, KCFI, symbol version, signature, call ABI or runtime
API compatibility. Unobserved fields are not covered.

If a kernel lacks the required BTF/DWARF evidence, compile
`native-types.c` with that kernel's exact prepared headers and configuration.
Keep its compiler, source revision, configuration and build commands with the
report. A header probe does not replace vmlinux evidence for a release.

## Native module build and QEMU regression

Use complete, trusted, matching kernel source/output trees on Linux with LLVM,
the appropriate Rust toolchain, `qemu-system-aarch64`, GNU `timeout`, `gzip`,
and an arm64 compiler with static libc. Do not alter a production kernel's
configuration to make the test pass.

Copy fixtures outside the checkout so builds never write into the repository:

```sh
mkdir -p /tmp/gki-module-probe
cp tests/gki-module-audit/{Kbuild,gki_audit_probe.c,native-types.c} /tmp/gki-module-probe/
make -C /path/to/kernel/source O=/path/to/kernel/output \
  ARCH=arm64 LLVM=1 M=/tmp/gki-module-probe native-types.o modules

export CC=aarch64-linux-gnu-gcc
export GEN_INIT_CPIO=/path/to/kernel/output/usr/gen_init_cpio
for cpus in 1 2; do
  sh tests/gki-module-audit/module-check.sh /path/to/Image \
    7.3.1-4k /tmp/gki-module-probe/gki_audit_probe.ko "$cpus" || exit 1
done
```

Keep any local-version/build flags consistent with the original kernel build.
Pass the image's **exact** `uname -r`; the example token is not universal.
Compile a separate probe for every old/new kernel; do not reuse a new module
with an old kernel merely because the branch or KMI number is unchanged.
The probe has empty native module init/exit functions and no SDK dependencies.

The guest uses no disks or network. Its PID 1 checks architecture, page size,
procfs, visible module presence after `finit_module`, and absence after
`delete_module`. There are no force-load flags. The host additionally checks
the exact release, observed online CPU count, load/unload markers, clean
shutdown and QEMU exit status, and rejects panic/Oops/BUG, kernel warnings,
sanitizer reports and CFI failures. A pass proves **this native fixture's**
load/unload only. It is not a NeverC-generated module or SDK runtime result.

## Migration gates still needed for a complete SDK release

1. Generate fresh, complete binary/config/export evidence for each new build.
2. Separate differing compile-time loader ABIs instead of loosening identity
   checks to reuse incompatible binaries. Preserve old profiles and artifacts.
3. Validate ordinary SDK headers and compiler-emitted modules independently;
   a native module or boot-only success does not establish either.
4. Run the supported runtime API and old-version regressions before promoting
   a new artifact or updating release pins.

This directory intentionally cannot mark those gates complete or change the
runtime's existing loose `COMPAT` behavior.
