/* SPDX-License-Identifier: GPL-2.0-only */
/* Independent, ordinary Linux module. No SDK calls, hooks or memory writes. */
#include <linux/init.h>
#include <linux/module.h>

static int __init audit_probe_init(void) { return 0; }
static void __exit audit_probe_exit(void) {}
module_init(audit_probe_init);
module_exit(audit_probe_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Standalone GKI module loader regression");
