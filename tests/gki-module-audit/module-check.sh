#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# Ordinary native module only. No SDK, disks, network or force-load options.
set -eu
export LC_ALL=C

if [ "$#" -ne 4 ]; then
  echo "usage: $0 IMAGE EXPECTED_RELEASE NATIVE_PROBE_MODULE 1|2" >&2
  exit 2
fi
image=$1
expected=$2
module=$3
cpus=$4
case "$cpus" in
  1|2) ;;
  *) echo "expected 1 or 2 vCPUs" >&2; exit 2 ;;
esac
# Keep the exact release a single log record. It is not interpolated into a
# shell command or a kernel argument.
if ! printf '%s\n' "$expected" | grep -Eq '^[A-Za-z0-9._+-]+$' ||
   [ "$(printf '%s\n' "$expected" | wc -l | tr -d ' ')" -ne 1 ]; then
  echo "expected a nonempty, single-line kernel release token" >&2
  exit 2
fi
if [ ! -s "$image" ] || [ ! -s "$module" ]; then
  echo "missing or empty Image or native probe module" >&2
  exit 2
fi

here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
trap 'exit 1' HUP INT TERM
cp "$module" "$tmp/gki_audit_probe.ko"
"${CC:-cc}" -Os -static -s -Wall -Wextra -Werror -o "$tmp/init" "$here/init.c"
gen=${GEN_INIT_CPIO:-gen_init_cpio}
case "$gen" in
  /*) ;;
  */*) gen="$PWD/$gen" ;;
esac
(
  cd "$tmp"
  "$gen" -t 0 -o init.cpio - <<'FILES'
dir /dev 0755 0 0
nod /dev/console 0600 0 0 c 5 1
dir /proc 0755 0 0
file /init init 0755 0 0
file /gki_audit_probe.ko gki_audit_probe.ko 0400 0 0
FILES
  gzip -n init.cpio
)

log=$tmp/console.log
status=0
timeout -k 3s 150s qemu-system-aarch64 -accel tcg,thread=multi \
  -machine virt,gic-version=3 -cpu max -m 2048M -smp "$cpus" \
  -nodefaults -no-reboot -display none -serial stdio -monitor none -nic none \
  -kernel "$image" -initrd "$tmp/init.cpio.gz" \
  -append "console=ttyAMA0,115200 rdinit=/init loglevel=6 panic=1" \
  </dev/null >"$log" 2>&1 || status=$?
cat "$log"
tr -d '\r' <"$log" >"$tmp/normalized.log"
check=$tmp/normalized.log
if [ "$status" -ne 0 ] ||
   ! grep -Fxq "MODULE_AUDIT PASS release=$expected arch=aarch64 pagesize=4096 cpus=$cpus" "$check" ||
   ! grep -Fxq "MODULE_AUDIT LOADED" "$check" ||
   ! grep -Fxq "MODULE_AUDIT UNLOADED" "$check" ||
   ! grep -Fq "reboot: Power down" "$check" ||
   grep -Eq 'Kernel panic|Oops:|BUG:|WARNING:|KASAN:|UBSAN:|CFI failure|MODULE_AUDIT FAIL' "$check"; then
  echo "Module check failed: expected $expected, $cpus vCPU(s), QEMU exit $status" >&2
  exit 1
fi
echo "Native module load/unload passed: $expected, $cpus vCPU(s)"
