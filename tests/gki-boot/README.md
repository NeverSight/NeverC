# Standalone arm64 GKI boot check

Use this to check a 4 KiB-page kernel image independently of the SDK. The
test builds a minimal initramfs and boots the image with QEMU TCG, without
disks, networking or external modules. It does not test module loading,
runtime compatibility or Android userspace.

On Linux, install `qemu-system-aarch64`, GNU `timeout`, `gzip`, and an arm64
C compiler with static libc. Set `CC=aarch64-linux-gnu-gcc` when cross-compiling.
Use the host `usr/gen_init_cpio` from a Linux kernel build, either on PATH
or via `GEN_INIT_CPIO`. The guest uses the ARM virt machine with EL2
enabled and the early PL011 console.

```sh
export GEN_INIT_CPIO=/path/to/kernel-build/usr/gen_init_cpio
for cpus in 1 2; do
  tests/gki-boot/boot-check.sh /path/to/Image 7.3.1-4k "$cpus" || exit 1
done
```

Pass the **exact** expected `uname -r` for the image, including any local
suffix. The test requires PID 1 to report that release, AArch64, a 4096-byte
page size and a successful procfs mount. QEMU must power down cleanly within
150 seconds. The serial log goes to standard output.
