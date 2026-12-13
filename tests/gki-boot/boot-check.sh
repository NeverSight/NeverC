#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# Standalone kernel boot only: no external modules, disks or network.
set -eu
export LC_ALL=C

if [ "$#" -ne 3 ] || [ -z "$2" ]; then
  echo "usage: $0 IMAGE EXPECTED_RELEASE 1|2" >&2
  exit 2
fi
image=$1
expected=$2
cpus=$3
case "$cpus" in
  1|2) ;;
  *) echo "expected 1 or 2 vCPUs" >&2; exit 2 ;;
esac
if [ ! -s "$image" ]; then
  echo "missing or empty kernel image: $image" >&2
  exit 2
fi

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
trap 'exit 1' HUP INT TERM
"${CC:-cc}" -Os -static -s -Wall -Wextra -o "$tmp/init" "$(dirname "$0")/init.c"

gen=${GEN_INIT_CPIO:-gen_init_cpio}
case "$gen" in
  /*) ;;
  */*) gen="$PWD/$gen" ;;
esac
(
  cd "$tmp"
  # Older GKI host tools write to stdout and do not implement -o.
  "$gen" -t 0 - >init.cpio <<'FILES'
dir /dev 0755 0 0
nod /dev/console 0600 0 0 c 5 1
dir /proc 0755 0 0
file /init init 0755 0 0
FILES
  gzip -n init.cpio
)

log=$tmp/console.log
status=0
# Some GKI builds (notably 612/KMI7) require EL2 during early boot.
# Keep the early PL011 console so a pre-init failure has a serial log.
timeout -k 3s 150s qemu-system-aarch64 -accel tcg,thread=multi \
  -machine virt,gic-version=3,virtualization=on -cpu max -m 2048M -smp "$cpus" \
  -nodefaults -no-reboot -display none -serial stdio -monitor none -nic none \
  -kernel "$image" -initrd "$tmp/init.cpio.gz" \
  -append "console=ttyAMA0,115200 earlycon=pl011,0x09000000 rdinit=/init loglevel=6 panic=1" \
  </dev/null >"$log" 2>&1 || status=$?
cat "$log"
if [ "$status" -ne 0 ] ||
   ! grep -Fq "BOOT_PROBE PASS release=$expected arch=aarch64 pid=1 pagesize=4096 proc=ok" "$log" ||
   ! grep -Fq "reboot: Power down" "$log" ||
   grep -Eq 'Kernel panic|Oops:|BUG:|BOOT_PROBE FAIL' "$log"; then
  echo "Boot check failed: expected $expected, $cpus vCPU(s), QEMU exit $status" >&2
  exit 1
fi
echo "Boot check passed: $expected, $cpus vCPU(s)"
