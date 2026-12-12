/* SPDX-License-Identifier: AGPL-3.0-only */
/* PID 1: test only gki_audit_probe in a disposable QEMU guest. */
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/mount.h>
#include <sys/reboot.h>
#include <sys/syscall.h>
#include <sys/utsname.h>
#include <unistd.h>

static int module_present(void) {
  FILE *file = fopen("/proc/modules", "r");
  char line[512];
  int present = 0;
  if (!file)
    return -1;
  while (fgets(line, sizeof(line), file))
    if (strncmp(line, "gki_audit_probe ", 16) == 0)
      present = 1;
  if (ferror(file))
    present = -1;
  fclose(file);
  return present;
}

int main(void) {
  if (getpid() != 1)
    return 1;
  int fd = open("/dev/console", O_WRONLY);
  int module = -1;
  int loaded = 0;
  int failure = 0;
  struct utsname info;
  if (fd < 0)
    goto poweroff;
  if (uname(&info) != 0 || strcmp(info.machine, "aarch64") != 0 ||
      sysconf(_SC_PAGESIZE) != 4096 ||
      mount("proc", "/proc", "proc", 0, NULL) != 0 ||
      module_present() != 0) {
    dprintf(fd, "MODULE_AUDIT FAIL setup errno=%d\n", errno);
    goto poweroff;
  }
  module = open("/gki_audit_probe.ko", O_RDONLY);
  if (module < 0 || syscall(SYS_finit_module, module, "", 0) != 0) {
    dprintf(fd, "MODULE_AUDIT FAIL load errno=%d\n", errno);
    goto cleanup;
  }
  loaded = 1;
  if (module_present() != 1) {
    dprintf(fd, "MODULE_AUDIT FAIL missing-after-load\n");
    failure = 1;
  } else {
    dprintf(fd, "MODULE_AUDIT LOADED\n");
  }
  if (syscall(SYS_delete_module, "gki_audit_probe", O_NONBLOCK) != 0) {
    dprintf(fd, "MODULE_AUDIT FAIL unload errno=%d\n", errno);
    goto cleanup;
  }
  loaded = 0;
  if (module_present() != 0) {
    dprintf(fd, "MODULE_AUDIT FAIL present-after-unload\n");
    goto cleanup;
  }
  dprintf(fd, "MODULE_AUDIT UNLOADED\n");
  if (!failure)
    dprintf(fd, "MODULE_AUDIT PASS release=%s arch=aarch64 pagesize=4096 cpus=%ld\n",
            info.release, sysconf(_SC_NPROCESSORS_ONLN));
cleanup:
  if (module >= 0)
    close(module);
  if (loaded)
    syscall(SYS_delete_module, "gki_audit_probe", O_NONBLOCK);
  umount("/proc");
poweroff:
  reboot(RB_POWER_OFF);
  for (;;)
    pause();
}
