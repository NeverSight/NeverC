/* SPDX-License-Identifier: AGPL-3.0-only */
/* PID 1 for the standalone arm64 GKI boot check. */
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/mount.h>
#include <sys/reboot.h>
#include <sys/utsname.h>
#include <unistd.h>

int main(void) {
  if (getpid() != 1)
    return 1;

  int console = open("/dev/console", O_WRONLY);
  struct utsname info;
  long page_size = sysconf(_SC_PAGESIZE);
  if (console >= 0 && uname(&info) == 0 &&
      strcmp(info.machine, "aarch64") == 0 && page_size == 4096 &&
      mount("proc", "/proc", "proc", 0, NULL) == 0) {
    dprintf(console, "BOOT_PROBE PASS release=%s arch=%s pid=1 pagesize=%ld proc=ok\n",
            info.release, info.machine, page_size);
    umount("/proc");
  } else {
    dprintf(console, "BOOT_PROBE FAIL\n");
  }

  reboot(RB_POWER_OFF);
  for (;;)
    pause();
}
