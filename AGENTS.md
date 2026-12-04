# NeverC agent guide

For an implementation request, identify what the user should observe and carry
the change through verification. Resolve reversible details from repository
conventions. Ask when a product decision would change the outcome or an action
needs credentials or authority the user has not provided. Continue independent
work while waiting. For diagnosis or review alone, report findings with the
code or test evidence that supports them.

## Task guides

Read the guide for the affected area and any directory-local `AGENTS.md` along
the paths you edit. Search long guides for the relevant command or symbol.

- [Local development](docs/local-dev.md#building) covers build profiles, setup,
  and [building with tests](docs/local-dev.md#building-with-tests).
- For C++ input, [the translation guide](docs/translate.md#setup-and-scalar-translation)
  shows how `neverc translate --from cpp` emits C23 for the compiler.
- Use the [DynCode compiler guide](docs/dyncode-compiler.md) and its focused
  design documents for DynCode pipeline changes.
- Use the [plugin API](docs/plugin-api.md) for public plugin ABI or phase hooks.
- Use [release builds](docs/release-builds.md) and the [release guide](release.md)
  for packaging or release workflows.
- Follow the [workflow trust skill](.agents/skills/neverc-workflow-trust/SKILL.md)
  when changing a GitHub workflow, action pin, or trigger. A workflow runs from
  the trusted branch. A fork must not be able to replace it or the actions it runs.
- Use the [x86 development notes](development.md) only for privileged-intrinsic
  lowering and generated intrinsic or instruction tables.
- Use the [roadmap](docs/roadmap.md) only when scoping planned product work.

## Implementation boundaries

Keep NeverC's source frontend C23-only. Before changing shared logic, check
its callers and preserve the CLI behavior and plugin contracts they rely on
outside the request. Keep target-specific ABI, object-format, linker, runtime,
and DynCode behavior in the layer that owns it. When changing a generated LLVM
table, update its source definition or generator and regenerate the table.

Preserve unrelated working-tree changes, ignored build trees, profiling data,
and local diagnostics. Use a separate worktree when switching branches would
disturb ongoing work. Limit formatting to touched files and edit third-party
sources only when the task requires it.

## Verification and reporting

Local build and test fixtures are disposable and have no production access.
Use the stage-1 `neverc` target for ordinary compiler work. Start with the
smallest test that would catch an incorrect result. For a diagnostic fix,
check the in-tree compiler's exit status and message. For a translation fix
affecting runtime behavior, compare the original C++ program and the compiled
C23 on the same target and inputs. Add a case when existing tests miss the
behavior.

Use stage 2 when testing embedded runtimes. In a test-enabled build, the full
`check-neverc` target already builds `neverc-embed-runtime-bitcode`. Broaden
to sanitizers, cross-target checks, or native CI when the change needs them.
Fix failures caused by the change and rerun the affected checks.

Write the final report for someone seeing the work for the first time. Lead
with the outcome, give the verification commands and results, and identify
material assumptions and any targets or configurations that remain unverified.
