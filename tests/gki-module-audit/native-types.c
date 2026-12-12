/* SPDX-License-Identifier: AGPL-3.0-only */
/* Native-header evidence only. Not a module and has no executable entry point. */
#include <linux/fs.h>
#include <linux/mm_types.h>
#include <linux/module.h>
#include <linux/rwsem.h>
#include <linux/sched/signal.h>

struct module __used audit_module_type;
struct rw_semaphore __used audit_rwsem_type;
struct mm_struct __used audit_mm_type;
struct signal_struct __used audit_signal_type;
struct inode __used audit_inode_type;
