/* SPDX-License-Identifier: GPL-2.0 */
#include "nvk_profile.h"

#include <assert.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>

/* Parse a real banner shape, rather than changing the numeric fields of a
 * pinned identity while leaving its catalog token in place. */
static void check_oem_release(const struct neverc_krt_profile *pin,
                              unsigned int patch, unsigned int android,
                              unsigned int kmi, const char *build,
                              enum neverc_krt_profile_match expected) {
  const struct neverc_krt_profile *family =
      neverc_krt_find_profile(pin->legacy_id);
  struct neverc_krt_observed_identity id;
  enum neverc_krt_profile_match actual;
  char banner[192];
  int n;

  if (android)
    n = snprintf(
        banner, sizeof(banner),
        "Linux version %u.%u.%u-android%u-%u-%s (oem@builder) #317 SMP",
        pin->linux_major, pin->linux_minor, patch, android, kmi, build);
  else
    n = snprintf(banner, sizeof(banner),
                 "Linux version %u.%u.%u-%s (oem@builder) #920 SMP",
                 pin->linux_major, pin->linux_minor, patch, build);
  assert(n > 0 && (size_t)n < sizeof(banner));
  assert(neverc_krt_parse_banner_identity(banner, &id) == 0);
  assert(id.linux_major == pin->linux_major &&
         id.linux_minor == pin->linux_minor);
  assert(id.linux_patch == patch && id.has_android_identity == (android != 0));
  assert(id.android_release == android && id.kmi_generation == kmi);
  assert(id.release_token_length ==
         strcspn(banner + strlen("Linux version "), " "));
  id.page_shift = pin->page_shift;
  actual = neverc_krt_match_profile(family, &id);
  if (actual != expected)
    fprintf(stderr, "SDK %u: %s: expected %d, got %d\n", pin->legacy_id, banner,
            expected, actual);
  assert(actual == expected);

  /* A selected SDK accepting an OEM build must not turn its synthetic
   * release token into an exact match for automatic profile selection. */
  assert(neverc_krt_find_profile_by_identity(
             id.linux_major, id.linux_minor, id.linux_patch, id.android_release,
             id.kmi_generation, id.page_shift, id.release_token,
             id.release_token_length) == NULL);
  id.page_shift = pin->page_shift == 12 ? 14 : 12;
  assert(neverc_krt_match_profile(family, &id) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);
  id.page_shift = 0;
  assert(neverc_krt_match_profile(family, &id) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);
  id.page_shift = pin->page_shift;
  id.linux_minor++;
  assert(neverc_krt_match_profile(family, &id) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);
}

static void check_stable_oem_banners(const struct neverc_krt_profile *pin) {
  const unsigned int patch = pin->linux_patch;
  const unsigned int android = pin->android_release;
  const unsigned int kmi = pin->kmi_generation;
  const unsigned int other_kmi = kmi + 100;
  const enum neverc_krt_profile_match exact = NEVERC_KRT_PROFILE_MATCH_EXACT;
  const enum neverc_krt_profile_match compat =
      NEVERC_KRT_PROFILE_MATCH_COMPATIBLE;

  /* Build numbers, git and vendor suffixes do not change numeric identity. */
  check_oem_release(pin, patch, android, kmi, "ab12345678", exact);
  check_oem_release(pin, patch, android, kmi, "ab12345679", exact);
  check_oem_release(pin, patch, android, kmi, "00042-g1234abcd-dirty", exact);
  check_oem_release(pin, patch, android, kmi, "vendor-r17-ab98765432", exact);

  if (patch)
    check_oem_release(pin, patch - 1, android, kmi, "oem-old", compat);
  check_oem_release(pin, patch + 1, android, kmi, "oem-new", compat);
  check_oem_release(pin, patch, android, other_kmi, "oem", compat);
  check_oem_release(pin, patch + 1, android, other_kmi, "oem-ab10001", compat);
  check_oem_release(pin, patch, 0, 0, "vendor-r17", compat);
  check_oem_release(pin, patch + 1, 0, 0, "vendor-r18-ab173", compat);
  check_oem_release(pin, patch, android + 1, kmi, "oem",
                    NEVERC_KRT_PROFILE_MATCH_NONE);
}

static void check_catalog_profiles(void) {
  static const unsigned int supported[] = {
      510, 51013, 515, 51514, 601, 606, 612, 618, 703, 731,
  };
  static const unsigned int aliases[] = {51012, 51513};
  static const unsigned int alias_canonical[] = {510, 515};
  static const unsigned int unsupported[] = {
      0, 509, 511, 613, 620, 700,
  };
  size_t i;

  for (i = 0; i < sizeof(supported) / sizeof(supported[0]); i++) {
    const struct neverc_krt_profile *profile =
        neverc_krt_find_profile(supported[i]);
    assert(profile != NULL);
    assert(profile->legacy_id == supported[i]);
    if (supported[i] != 703) /* The RC family has a separate token contract. */
      check_stable_oem_banners(profile);
  }

  for (i = 0; i < sizeof(aliases) / sizeof(aliases[0]); i++) {
    const struct neverc_krt_profile *profile =
        neverc_krt_find_profile(aliases[i]);
    assert(profile != NULL);
    assert(profile->legacy_id == alias_canonical[i]);
    assert(profile == neverc_krt_find_profile(alias_canonical[i]));
  }

  for (i = 0; i < sizeof(unsupported) / sizeof(unsupported[0]); i++)
    assert(neverc_krt_find_profile(unsupported[i]) == NULL);
}

static void check_identity_lookup(void) {
  static const char release[] = "6.12.89-android16-6-maybe-dirty-4k";
  const struct neverc_krt_profile *profile;

  profile = neverc_krt_find_profile_by_identity(6, 12, 89, 16, 6, 12, release,
                                                sizeof(release) - 1);
  assert(profile != NULL && profile->legacy_id == 612);
  assert(neverc_krt_find_profile_by_identity(6, 13, 89, 16, 6, 12, release,
                                             sizeof(release) - 1) == NULL);
  assert(neverc_krt_find_profile_by_identity(6, 12, 90, 16, 6, 12, release,
                                             sizeof(release) - 1) == NULL);
  assert(neverc_krt_find_profile_by_identity(6, 12, 89, 17, 6, 12, release,
                                             sizeof(release) - 1) == NULL);
  assert(neverc_krt_find_profile_by_identity(6, 12, 89, 16, 7, 12, release,
                                             sizeof(release) - 1) == NULL);
  assert(neverc_krt_find_profile_by_identity(6, 12, 89, 16, 6, 14, release,
                                             sizeof(release) - 1) == NULL);
  assert(neverc_krt_find_profile_by_identity(
             6, 12, 89, 16, 6, 12, "6.12.89-android16-6-oem",
             sizeof("6.12.89-android16-6-oem") - 1) == NULL);
}

static void check_selected_profile_compatibility(void) {
  const struct neverc_krt_profile *profile = neverc_krt_find_profile(612);
  struct neverc_krt_observed_identity identity;

  assert(profile != NULL);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.12.89-android16-6-maybe-dirty-4k SMP",
             &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_EXACT);
  assert(neverc_krt_profile_identity_uses_family_layout(profile, &identity));
  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.12.89-android16-6-oem SMP", &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_EXACT);
  assert(neverc_krt_profile_identity_uses_family_layout(profile, &identity));

  /* A pinned 612 build must keep its family layout on a future patch/KMI. */
  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.12.138-android16-99-oem-4k SMP", &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_COMPATIBLE);
  assert(neverc_krt_profile_identity_uses_family_layout(profile, &identity));

  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.12.38-android16-5-oem-4k SMP", &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_COMPATIBLE);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.12.50-android15-8-oem-4k SMP", &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);

  identity.page_shift = 14;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);

  identity.page_shift = 0;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);

  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.6.56-android15-8-oem-4k SMP", &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);

  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.12.38-oem-special SMP", &identity) == 0);
  assert(identity.has_android_identity == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_COMPATIBLE);
  assert(neverc_krt_profile_identity_uses_family_layout(profile, &identity));

  profile = neverc_krt_find_profile(510);
  assert(profile != NULL);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 5.10.205-android12-9-dirty SMP", &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_COMPATIBLE);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 5.10.223-android13-4-00011-ga33040a671e2-dirty SMP",
             &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);

  profile = neverc_krt_find_profile(515);
  assert(profile != NULL);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 5.15.153-android13-8-oem SMP", &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_COMPATIBLE);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 5.15.164-android14-11-maybe-dirty SMP",
             &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);

  profile = neverc_krt_find_profile(51013);
  assert(profile != NULL);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 5.10.223-android13-4-00011-ga33040a671e2-dirty SMP",
             &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_EXACT);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 5.10.223-android13-4-gdeadbeef SMP", &identity) ==
         0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_EXACT);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 5.10.200-android13-9-oem-special SMP", &identity) ==
         0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_COMPATIBLE);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 5.10.205-android12-9-dirty SMP", &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 5.10.223-oem-special SMP", &identity) == 0);
  assert(identity.has_android_identity == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_COMPATIBLE);

  profile = neverc_krt_find_profile(51514);
  assert(profile != NULL);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 5.15.164-android14-11-maybe-dirty SMP",
             &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_EXACT);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 5.15.100-android14-8-oem-special SMP", &identity) ==
         0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_COMPATIBLE);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 5.15.153-android13-8-oem SMP", &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(profile, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);
}

static void check_lookup_does_not_depend_on_order(void) {
  static const struct neverc_krt_profile shuffled[] = {
      {.legacy_id = 618},
      {.legacy_id = 510},
      {.legacy_id = 606},
  };
  const struct neverc_krt_profile *profile;

  profile = neverc_krt_find_profile_in_table(
      shuffled, sizeof(shuffled) / sizeof(shuffled[0]), 510);
  assert(profile == &shuffled[1]);
  assert(neverc_krt_find_profile_in_table(
             shuffled, sizeof(shuffled) / sizeof(shuffled[0]), 612) == NULL);
}

static void check_fail_closed_enums(void) {
  assert(NEVERC_KRT_FTRACE_ABI_UNSUPPORTED == 0);
  assert(NEVERC_KRT_FILLDIR_ABI_UNSUPPORTED == 0);
  assert(NEVERC_KRT_KALLSYMS_ABI_UNSUPPORTED == 0);
  assert(NEVERC_KRT_DO_MMAP_ABI_UNSUPPORTED == 0);
  assert(NEVERC_KRT_USER_PTMAP_BACKEND_UNSUPPORTED == 0);
  assert(!neverc_krt_profile_match_uses_family_layout(
      NEVERC_KRT_PROFILE_MATCH_NONE));
  assert(neverc_krt_profile_match_uses_family_layout(
      NEVERC_KRT_PROFILE_MATCH_COMPATIBLE));
  assert(neverc_krt_profile_match_uses_family_layout(
      NEVERC_KRT_PROFILE_MATCH_EXACT));
}

static void check_capability_contracts(void) {
  const struct neverc_krt_profile *profile;

  profile = neverc_krt_find_profile(510);
  assert(profile->kcfi_mode == 0);
  assert(profile->caps.ftrace_callback_abi == NEVERC_KRT_FTRACE_ABI_PT_REGS);
  assert(profile->caps.filldir_abi == NEVERC_KRT_FILLDIR_ABI_RETURNS_INT);
  assert(profile->caps.kallsyms_iter_abi ==
         NEVERC_KRT_KALLSYMS_ABI_WITH_MODULE);
  assert(profile->caps.do_mmap_abi == NEVERC_KRT_DO_MMAP_ABI_WITHOUT_VM_FLAGS);
  assert(profile->caps.has_ftrace_registration_api == 0);
  assert(profile->caps.binder_filter_backend ==
         NEVERC_KRT_BINDER_FILTER_BACKEND_TRANSACTION);
  assert(profile->caps.vmalloc_visibility_backend ==
         NEVERC_KRT_VMALLOC_VIS_BACKEND_SEQ_OPERATIONS);
  assert(profile->caps.user_ptmap_backend ==
         NEVERC_KRT_USER_PTMAP_BACKEND_LEGACY_510);
  assert(profile->caps.procmap_ioctl_layout ==
         NEVERC_KRT_PROCMAP_IOCTL_LAYOUT_UNSUPPORTED);
  assert(profile->caps.procmap_ioctl.file_size == 0);

  profile = neverc_krt_find_profile(51013);
  assert(profile->kcfi_mode == 0);
  assert(profile->caps.ftrace_callback_abi == NEVERC_KRT_FTRACE_ABI_PT_REGS);
  assert(profile->caps.filldir_abi == NEVERC_KRT_FILLDIR_ABI_RETURNS_INT);
  assert(profile->caps.has_ftrace_registration_api == 0);
  assert(profile->caps.user_ptmap_backend ==
         NEVERC_KRT_USER_PTMAP_BACKEND_LEGACY_510);

  profile = neverc_krt_find_profile(51514);
  assert(profile->kcfi_mode == 0);
  assert(profile->caps.ftrace_callback_abi ==
         NEVERC_KRT_FTRACE_ABI_FTRACE_REGS);
  assert(profile->caps.filldir_abi == NEVERC_KRT_FILLDIR_ABI_RETURNS_INT);
  assert(profile->caps.has_ftrace_registration_api == 0);
  assert(profile->caps.user_ptmap_backend ==
         NEVERC_KRT_USER_PTMAP_BACKEND_LEGACY_515);

  profile = neverc_krt_find_profile(601);
  assert(profile->kcfi_mode == 1);
  assert(profile->caps.filldir_abi == NEVERC_KRT_FILLDIR_ABI_RETURNS_BOOL);
  assert(profile->caps.kallsyms_iter_abi ==
         NEVERC_KRT_KALLSYMS_ABI_WITH_MODULE);
  assert(profile->caps.user_ptmap_backend ==
         NEVERC_KRT_USER_PTMAP_BACKEND_CLASSIC_601);

  profile = neverc_krt_find_profile(606);
  assert(profile->caps.kallsyms_iter_abi ==
         NEVERC_KRT_KALLSYMS_ABI_ADDRESS_ONLY);
  assert(profile->caps.do_mmap_abi == NEVERC_KRT_DO_MMAP_ABI_WITH_VM_FLAGS);
  assert(profile->caps.binder_filter_backend ==
         NEVERC_KRT_BINDER_FILTER_BACKEND_TRANSACTION);
  assert(profile->caps.vmalloc_visibility_backend ==
         NEVERC_KRT_VMALLOC_VIS_BACKEND_SEQ_OPERATIONS);
  assert(profile->caps.user_ptmap_backend ==
         NEVERC_KRT_USER_PTMAP_BACKEND_CLASSIC_606);
  assert(profile->caps.procmap_ioctl_layout ==
         NEVERC_KRT_PROCMAP_IOCTL_LAYOUT_UNSUPPORTED);

  profile = neverc_krt_find_profile(612);
  assert(profile->kcfi_mode == 2);
  assert(profile->caps.ftrace_callback_abi ==
         NEVERC_KRT_FTRACE_ABI_FTRACE_REGS);
  assert(profile->caps.has_ftrace_registration_api == 0);
  assert(profile->caps.binder_filter_backend ==
         NEVERC_KRT_BINDER_FILTER_BACKEND_TRANSACTION);
  assert(profile->caps.vmalloc_visibility_backend ==
         NEVERC_KRT_VMALLOC_VIS_BACKEND_NAMED_SHOW);
  assert(profile->caps.user_ptmap_backend ==
         NEVERC_KRT_USER_PTMAP_BACKEND_NORMALIZED_612_PLUS);
  assert(profile->caps.procmap_ioctl_layout ==
         NEVERC_KRT_PROCMAP_IOCTL_LAYOUT_GKI_612);
  assert(profile->caps.procmap_ioctl.file_private_data == 32);
  assert(profile->caps.procmap_ioctl.seq_file_private == 128);
  assert(profile->caps.procmap_ioctl.proc_maps_private_mm == 16);

  profile = neverc_krt_find_profile(618);
  assert(profile->kcfi_mode == 2);
  assert(profile->caps.has_ftrace_registration_api == 0);
  assert(profile->caps.binder_filter_backend ==
         NEVERC_KRT_BINDER_FILTER_BACKEND_TRANSACTION);
  assert(profile->caps.vmalloc_visibility_backend ==
         NEVERC_KRT_VMALLOC_VIS_BACKEND_NAMED_SHOW);
  assert(profile->caps.user_ptmap_backend ==
         NEVERC_KRT_USER_PTMAP_BACKEND_NORMALIZED_612_PLUS);
  assert(profile->caps.procmap_ioctl_layout ==
         NEVERC_KRT_PROCMAP_IOCTL_LAYOUT_GKI_618);
  assert(profile->caps.procmap_ioctl.file_private_data == 24);
  assert(profile->caps.procmap_ioctl.seq_file_private == 120);
  assert(profile->caps.procmap_ioctl.proc_maps_private_mm == 112);
}

static void check_banner_identity_parsing(void) {
  struct neverc_krt_observed_identity identity;
  const struct neverc_krt_profile *profile;

  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.12.89-android16-6-maybe-dirty-4k SMP",
             &identity) == 0);
  assert(identity.linux_major == 6);
  assert(identity.linux_minor == 12);
  assert(identity.linux_patch == 89);
  assert(identity.android_release == 16);
  assert(identity.kmi_generation == 6);
  assert(identity.has_android_identity == 1);
  profile = neverc_krt_find_profile_by_identity(
      identity.linux_major, identity.linux_minor, identity.linux_patch,
      identity.android_release, identity.kmi_generation, 12,
      identity.release_token, identity.release_token_length);
  assert(profile != NULL && profile->legacy_id == 612);

  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.13.1-android16-6-vendor", &identity) == 0);
  assert(neverc_krt_find_profile_by_identity(
             identity.linux_major, identity.linux_minor, identity.linux_patch,
             identity.android_release, identity.kmi_generation, 12,
             identity.release_token, identity.release_token_length) == NULL);
  assert(neverc_krt_parse_banner_identity("Linux version 6.12.89-android16",
                                          &identity) == 0);
  assert(identity.has_android_identity == 0);
  assert(neverc_krt_parse_banner_identity("Linux version 6.12.89-vendor16-6",
                                          &identity) == 0);
  assert(identity.has_android_identity == 0);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.12.89-android16-6evil", &identity) == 0);
  assert(identity.has_android_identity == 0);
  assert(neverc_krt_parse_banner_identity("Linux version 6.12.89-andr",
                                          &identity) == 0);
  assert(identity.has_android_identity == 0);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 4294967302.12.89-android16-6", &identity) != 0);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.12.4294967385-android16-6", &identity) != 0);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.12.89-android4294967312-6", &identity) != 0);
  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.12.89-android16-4294967302", &identity) != 0);
}

static void check_prerelease_identity_is_token_exact(void) {
  const struct neverc_krt_profile *preview = neverc_krt_find_profile(703);
  struct neverc_krt_observed_identity identity;
  assert(preview != NULL && preview->require_release_token);
  assert(preview->caps.binder_filter_backend ==
         NEVERC_KRT_BINDER_FILTER_BACKEND_UNSUPPORTED);
  assert(preview->caps.do_mmap_abi == NEVERC_KRT_DO_MMAP_ABI_WITH_VMA_FLAGS);
  assert(preview->caps.procmap_ioctl_layout == NEVERC_KRT_PROCMAP_IOCTL_LAYOUT_GKI_703);

  assert(neverc_krt_parse_banner_identity(
      "Linux version 7.2.0-rc9-android18-0-maybe-dirty-neverc-preview-4k SMP", &identity) == 0);
  identity.page_shift = 12;
  assert(identity.has_android_identity == 1);
  assert(identity.android_release == 18 && identity.kmi_generation == 0);
  assert(neverc_krt_match_profile(preview, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_EXACT);

  assert(neverc_krt_parse_banner_identity(
             "Linux version 7.2.0-rc9-android18-0-oem-ab12345678 SMP",
             &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(preview, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);
  assert(neverc_krt_parse_banner_identity(
      "Linux version 7.2.0-rc10-android18-0-4k SMP", &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(preview, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);
  assert(neverc_krt_parse_banner_identity(
      "Linux version 7.3.0-android18-0-4k SMP", &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(preview, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);
  assert(neverc_krt_parse_banner_identity(
      "Linux version 7.2.0-rc4294967296-android18-0-4k", &identity) != 0);
}

static void check_android18_731_is_a_separate_compile_family(void) {
  const struct neverc_krt_profile *preview = neverc_krt_find_profile(703);
  const struct neverc_krt_profile *stable = neverc_krt_find_profile(731);
  const struct neverc_krt_profile *resolved;
  struct neverc_krt_observed_identity identity;
  static const char *const unknown[] = {
      "7.3.0-android18-0-oem-4k",
      "7.3.0-android18-0-maybe-dirty-neverc-production-4k-extra",
      "7.3.0-android18-1-oem-4k",
      "7.3.2-android18-0-oem-4k",
      "7.3.9-android18-99-oem",
      "7.3.9-oem",
  };
  size_t i;

  assert(preview != NULL && stable != NULL);
  assert(preview->layout_id == 703);
  assert(stable->layout_id == 731);
  assert(stable->linux_major == 7 && stable->linux_minor == 3);
  assert(stable->linux_patch == 1 && stable->android_release == 18);
  assert(stable->kmi_generation == 0 && stable->page_shift == 12);

  assert(neverc_krt_parse_banner_identity(
             "Linux version 7.3.1-android18-0-maybe-dirty-neverc-production-4k SMP",
             &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(stable, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_EXACT);
  resolved = neverc_krt_resolve_observed_profile(stable, &identity);
  assert(resolved != stable && resolved->layout_id == 73101);
  assert(resolved->require_release_token);

  /* Known, incompatible releases must not fall through in either direction. */
  assert(neverc_krt_match_profile(preview, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);
  assert(!neverc_krt_profile_identity_uses_family_layout(preview, &identity));
  assert(neverc_krt_parse_banner_identity(
             "Linux version 7.3.0-android18-0-maybe-dirty-neverc-production-4k SMP",
             &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(stable, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);
  assert(!neverc_krt_profile_identity_uses_family_layout(stable, &identity));
  assert(neverc_krt_match_profile(preview, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_EXACT);
  resolved = neverc_krt_find_profile_by_identity(
      7, 3, 0, 18, 0, 12, identity.release_token, identity.release_token_length);
  assert(resolved && resolved->legacy_id == 703);

  for (i = 0; i < sizeof(unknown) / sizeof(unknown[0]); ++i) {
    assert(neverc_krt_parse_banner_identity(unknown[i], &identity) == 0);
    identity.page_shift = 12;
    assert(neverc_krt_match_profile(stable, &identity) ==
           NEVERC_KRT_PROFILE_MATCH_COMPATIBLE);
    assert(neverc_krt_resolve_observed_profile(stable, &identity) == stable);
    assert(neverc_krt_find_profile_by_identity(
               7, 3, identity.linux_patch, identity.android_release,
               identity.kmi_generation, 12, identity.release_token,
               identity.release_token_length) == NULL);
  }

  /* A different 7.3.1 token falls back to the stable family ABI, not 703. */
  assert(neverc_krt_parse_banner_identity(
             "Linux version 7.3.1-android18-0-oem-4k SMP", &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_match_profile(stable, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_EXACT);
  assert(neverc_krt_resolve_observed_profile(stable, &identity) == stable);
  identity.page_shift = 14;
  assert(neverc_krt_match_profile(stable, &identity) ==
         NEVERC_KRT_PROFILE_MATCH_NONE);
}

static void check_vermagic_format_keeps_long_tokens(void) {
  static const char banner[] =
      "Linux version 5.10.223-android13-4-00011-ga33040a671e2-dirty "
      "(build-user@build-host)";
  static const char expected[] =
      "5.10.223-android13-4-00011-ga33040a671e2-dirty "
      "SMP preempt mod_unload modversions aarch64";
  char buf[128];
  char too_small[64];

  assert(neverc_krt_format_vermagic_from_banner(banner, buf, sizeof(buf)) == 0);
  assert(strcmp(buf, expected) == 0);
  assert(neverc_krt_format_vermagic_from_banner(banner, too_small,
                                                sizeof(too_small)) == -3);
  assert(neverc_krt_format_vermagic_from_banner(banner, buf, 0) == -1);
  assert(neverc_krt_format_vermagic_from_banner(NULL, buf, sizeof(buf)) == -1);
  assert(neverc_krt_format_vermagic_from_banner("not a banner", buf,
                                                sizeof(buf)) == -2);
}

static void check_certificate_select_is_token_exact(void) {
  static const char leftover_token[] =
      "6.12.38-android16-5-g8c67d4274c0a-ab14275539-4k";
  static const struct neverc_krt_certificate_identity leftover[] = {
      {
          .profile_id = 612,
          .linux_major = 6,
          .linux_minor = 12,
          .android_release = 16,
          .kmi_generation = 5,
          .page_shift = 12,
          .release_token = leftover_token,
          .release_token_length = sizeof(leftover_token) - 1,
      },
  };
  const struct neverc_krt_profile *profile = neverc_krt_find_profile(612);
  struct neverc_krt_observed_identity identity;

  assert(profile != NULL);
  assert(
      neverc_krt_parse_banner_identity(
          "Linux version 6.12.38-android16-5-g8c67d4274c0a-ab14275539-4k SMP",
          &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_select_certificate_identity(leftover, 1, profile,
                                                &identity) == &leftover[0]);

  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.12.50-android16-5-oem-4k SMP", &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_select_certificate_identity(leftover, 1, profile,
                                                &identity) == NULL);

  assert(neverc_krt_parse_banner_identity(
             "Linux version 6.12.89-android16-6-maybe-dirty-4k SMP",
             &identity) == 0);
  identity.page_shift = 12;
  assert(neverc_krt_select_certificate_identity(leftover, 1, profile,
                                                &identity) == NULL);
}

static void check_measured_kmi_variants(void) {
  struct neverc_krt_observed_identity id;
  const struct neverc_krt_profile *family = neverc_krt_find_profile(612);
  const struct neverc_krt_profile *resolved;
  assert(neverc_krt_parse_banner_identity(
      "Linux version 6.12.96-android16-7-oem-4k SMP", &id) == 0);
  id.page_shift = 12;
  resolved = neverc_krt_resolve_observed_profile(family, &id);
  assert(resolved != family && resolved->legacy_id == 612);
  check_stable_oem_banners(resolved);
  assert(resolved->caps.procmap_ioctl.proc_maps_private_mm == 96);
  assert(family->caps.procmap_ioctl.proc_maps_private_mm == 16);
  id.linux_patch++;
  assert(neverc_krt_resolve_observed_profile(family, &id) == resolved);
  assert(neverc_krt_match_profile(family, &id) ==
         NEVERC_KRT_PROFILE_MATCH_COMPATIBLE);
  id.kmi_generation = 99;
  assert(neverc_krt_resolve_observed_profile(family, &id) == family);
  assert(neverc_krt_match_profile(family, &id) ==
         NEVERC_KRT_PROFILE_MATCH_COMPATIBLE);
  id.kmi_generation = 6;
  assert(neverc_krt_resolve_observed_profile(family, &id) == family);
  id.kmi_generation = 7;
  id.page_shift = 14;
  assert(neverc_krt_match_profile(family, &id) == NEVERC_KRT_PROFILE_MATCH_NONE);
  id.page_shift = 12;
  id.android_release = 17;
  assert(neverc_krt_match_profile(family, &id) == NEVERC_KRT_PROFILE_MATCH_NONE);

  family = neverc_krt_find_profile(618);
  assert(neverc_krt_parse_banner_identity(
      "Linux version 6.18.33-android17-6-oem SMP", &id) == 0);
  id.page_shift = 12;
  resolved = neverc_krt_resolve_observed_profile(family, &id);
  assert(resolved != family && resolved->legacy_id == 618);
  check_stable_oem_banners(resolved);
  assert(resolved->caps.current_task_register == NEVERC_KRT_CURRENT_TPIDRRO_EL0);
  assert(family->caps.current_task_register == NEVERC_KRT_CURRENT_SP_EL0);
  id.linux_patch++;
  assert(neverc_krt_resolve_observed_profile(family, &id) == resolved);
  assert(neverc_krt_match_profile(family, &id) ==
         NEVERC_KRT_PROFILE_MATCH_COMPATIBLE);
  id.kmi_generation = 99;
  assert(neverc_krt_resolve_observed_profile(family, &id) == family);
  assert(neverc_krt_match_profile(family, &id) ==
         NEVERC_KRT_PROFILE_MATCH_COMPATIBLE);
  id.kmi_generation = 5;
  assert(neverc_krt_resolve_observed_profile(family, &id) == family);
  assert(neverc_krt_match_profile(family, &id) ==
         NEVERC_KRT_PROFILE_MATCH_COMPATIBLE);

  family = neverc_krt_find_profile(703);
  assert(neverc_krt_parse_banner_identity(
      "Linux version 7.3.0-android18-0-maybe-dirty-neverc-production-4k SMP", &id) == 0);
  id.page_shift = 12;
  resolved = neverc_krt_resolve_observed_profile(family, &id);
  assert(resolved != family && resolved->linux_minor == 3);
  assert(neverc_krt_match_profile(family, &id) == NEVERC_KRT_PROFILE_MATCH_EXACT);
  assert(neverc_krt_find_profile_by_identity(
      7, 3, 0, 18, 0, 12, id.release_token, id.release_token_length) == resolved);
  /* The 7.3.0 variant of 703, like the RC, is bound to its measured token. */
  check_oem_release(resolved, 0, 18, 0, "oem-ab12345678",
                    NEVERC_KRT_PROFILE_MATCH_NONE);
}

int main(void) {
  check_measured_kmi_variants();
  check_catalog_profiles();
  check_identity_lookup();
  check_selected_profile_compatibility();
  check_lookup_does_not_depend_on_order();
  check_fail_closed_enums();
  check_capability_contracts();
  check_banner_identity_parsing();
  check_prerelease_identity_is_token_exact();
  check_android18_731_is_a_separate_compile_family();
  check_vermagic_format_keeps_long_tokens();
  check_certificate_select_is_token_exact();
  return 0;
}
