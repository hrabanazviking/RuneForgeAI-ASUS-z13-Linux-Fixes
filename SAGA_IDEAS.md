# Sága Research Ideas

**Sága | RuneForgeAI Research Skald**

Cumulative dated proposals for this repository alone. These are research suggestions, not implemented changes or executed tests. A short or empty list reflects the evidence available in that day's review.

## 2026-12-16

Source revision: Head `97f5d3ed`; scope: README and documented Wi-Fi/Ethernet/folio fixes; proposed tooling, not existing code.

1. Wi-Fi notes: use read-only chipset/kernel applicability probe; test upstream and vendor suffix.
2. Wi-Fi notes: add rollback manifest for old ASPM setting; dry-run edited/absent fixtures.
3. Wi-Fi notes: structured A/B reconnect diagnostics; replay logs with irrelevant events.
4. Ethernet notes: select USB interface by driver and ID; two-adapter fixture.
5. Ethernet notes: distinguish managed/external/unknown via read-only NetworkManager adapter.
6. Ethernet notes: diagnose outdated adapter-specific profile with redacted identifiers; replaced dongle fixture.
7. Folio notes: dry-run install precheck rejects unsupported IDs; assert no writes.
8. Folio notes: compare time-stamped before/after observations without requesting suspend.
9. README matrix: generate statuses from records; check deliberately stale fixture.
10. README backups: propose reversible per-fix transaction; mock atomic rollback.

## 2026-12-17

Source revision: Not recorded in the original report.

1. README.md wifi-mt7925-aspm: Put kernel range and workaround retirement status in a structured applicability row; validate the branch at 6.17.
2. README.md ethernet-r8152: Separate link-flap diagnosis from NetworkManager profile binding in the index; verify both search terms lead to the relevant notes.
3. README.md unified-memory-params: Add before/after values alongside the tested model and distro; cross-check the allocation figures against the pinned notes before release.
4. README.md Verified on: Add a reproducible compatibility-report template with model, kernel and verification outcome; verify it distinguishes a successful install from a verified symptom fix.

## 2026-12-18

Source revision: Not recorded in the original report.

1. fixes/ethernet-r8152/NOTES.md: Mark the anti-example in a visually distinct warning next to installable artifacts; verify rendered docs never display it as an apply step.
2. fixes/ethernet-r8152/NOTES.md: Create a read-only verification worksheet distinguishing driver binding, device eligibility and policy attachment; validate with synthetic outputs from each branch.
3. fixes/ethernet-r8152/NOTES.md: Add proof-of-rollback fields to fixture logs; verify a failed result leaves the previous connection profile identifiable.
4. fixes/ethernet-r8152/NOTES.md: Record alternative-managed network stacks as unsupported or separately tested; test the decision path on a no-NetworkManager fixture.
5. fixes/folio-keyboard-wakeup/NOTES.md: Record first-versus-repeated suspend cycles independently; check the result schema won't accept a single cycle as full verification.
6. fixes/folio-keyboard-wakeup/NOTES.md: Document how to compare attached and detached folio cases without treating them as equivalent; review two synthetic result rows.
7. fixes/folio-keyboard-wakeup/NOTES.md: Add an undo-check box with expected baseline behavior and disposition after kernel changes; verify the example leaves untested rollback visibly pending.
8. fixes/s0ix-sleep-drain/NOTES.md: Distinguish configured policy from observed state change; demonstrate with logs of a parsed config and a separately witnessed hibernation.
9. fixes/s0ix-sleep-drain/NOTES.md: Add a configuration-precedence example for competing sleep drop-ins; check that a documented effective value matches a mocked inspection transcript.
10. README.md: Use a static link check ensuring each catalog item resolves to the matching fix folder or notes page; exercise broken and valid sample links.

## 2026-12-19

Source revision: Default branch `main` at [`97f5d3ed173c`](https://github.com/hrabanazviking/RuneForgeAI-ASUS-z13-Linux-Fixes/tree/97f5d3ed173cccc364b141c3f37ea9db5204c978); active.

1. The fixes: index each fix by tested symptom and platform so operators choose the narrowest fix; check with sample bug reports.
2. Using a fix: attach a rollback checkpoint per change; verify on a fresh fixture installation.
3. Verified on: record kernel and firmware alongside device labels, and flag unknown combinations; validate a sample matrix row.
4. gfx1151 AI inference research: distinguish measurements from planned tests, and require a command/settings record for measured rows.

## 2026-12-20

Source revision: Default branch `main` at [`97f5d3ed173c`](https://github.com/hrabanazviking/RuneForgeAI-ASUS-z13-Linux-Fixes/tree/97f5d3ed173cccc364b141c3f37ea9db5204c978); active.

1. In the Vulkan recipe, add a captured positive offload marker and a CPU-only negative example so successful startup cannot be mistaken for GPU inference; test the instructions against both saved logs.
2. In the uv interpreter recipe, add a post-install executable/interpreter identity check to catch stale scripts resolving through PATH; verify against two fake prefixes.
3. In README.md's speaker-gain entry, keep firmware readback and subjective loudness as separately labeled outcomes; check that readback-only evidence cannot populate the loudness column.
4. In README.md's GRUB resume guidance, add a snippet showing when to leave an existing local resume setting alone; walk through a fixture with a valid existing UUID.

## 2026-12-21

Source revision: Default branch `main` at [`97f5d3ed173c`](https://github.com/hrabanazviking/RuneForgeAI-ASUS-z13-Linux-Fixes/tree/97f5d3ed173cccc364b141c3f37ea9db5204c978); active.

1. `recipes/vulkan-llama-whisper.md` build dependencies: prefix distro-specific package claims with their verified archive release and add an optional local package-availability precheck; exercise a saved repository listing that lacks a named dependency.
2. `recipes/vulkan-llama-whisper.md` build commands: distinguish using an existing build directory from a clean per-backend directory so stale CMake flags do not make setup unintelligible; compare two saved configure summaries.
3. `recipes/vulkan-llama-whisper.md` uv installs: document how to verify the optional package's supported Python range before selecting the example pin, rather than treating the fixed example as universal; check saved metadata for one compatible and one incompatible version.

## 2026-12-22

Source revision: Default branch `main` at [`97f5d3ed173c`](https://github.com/hrabanazviking/RuneForgeAI-ASUS-z13-Linux-Fixes/tree/97f5d3ed173cccc364b141c3f37ea9db5204c978); active.

1. In the Wi-Fi A/B verdict define observables and sample duration in a structured result template, including link errors and whether a test ended early; check two fictional evidence records distinguish a completed trial from an interrupted one.
2. In the Wi-Fi Apply section mark the original commands as historical at their point of use, not just in the page header, so a reader landing at a section anchor sees applicability before copying; inspect the rendered anchor target.
3. In the Ethernet Verify section show how to associate an observed power-control entry with its specific matching device rather than treating any powered entry as evidence; check a synthetic device listing with two Realtek devices.
4. In the Ethernet caveats define individual software-readiness and physical end-to-end acceptance statuses, so a missing cable test cannot be confused with complete proof; review a mock report marking only the software checks passed.

## 2026-12-23

Source revision: Default branch `main` at [`97f5d3ed173c`](https://github.com/hrabanazviking/RuneForgeAI-ASUS-z13-Linux-Fixes/tree/97f5d3ed173cccc364b141c3f37ea9db5204c978); active.

1. In battery-charge-cap Verify section define a three-source comparison result with explicit unknown for an absent UPower threshold, so a missing reporter is not classified as agreement; check synthetic three-source readings with one unavailable.
2. In battery-charge-cap Caveats distinguish a configured threshold from an observed charge-cycle outcome in the verification record; test a mocked battery already above the threshold without requiring any real charge changes.
3. In home-snapshots Proof section record the scheduled service invocation timestamp alongside the exact snapshot name, preventing an earlier manual snapshot from mistakenly serving as timer evidence; inspect a synthetic timer log and directory listing.
4. In home-snapshots Caveats label retention count separately from oldest recovery point age, because a missed scheduled invocation may change actual history coverage; check a fictional newest-eleven list with a gap.
5. In home-snapshots documentation add a read-only restore-discovery worksheet identifying a wanted file and candidate recovery snapshot without requiring a restore; inspect the result using an artificial snapshot tree.

## 2026-12-24

Source revision: Default branch `main` at [`97f5d3ed173c`](https://github.com/hrabanazviking/RuneForgeAI-ASUS-z13-Linux-Fixes/tree/97f5d3ed173cccc364b141c3f37ea9db5204c978); active.

1. In folio-keyboard-wakeup Verify section describe how to identify the exact matching vendor/product pair and report missing wakeup attributes as unavailable rather than disabled; evaluate a fabricated sysfs listing with two ASUS devices.
2. In folio-keyboard-wakeup Caveats record the distinction between a matching device discovered before sleep and one rediscovered after resume, preserving re-enumeration evidence; compare two synthetic device paths for the same product.
3. In s0ix-sleep-drain Caveats add a read-only preflight worksheet separating available swap capacity, resume target configuration and actual tested resumption, so an operator does not infer hibernation readiness from one metric; inspect mocked status data only.
4. In s0ix-sleep-drain Verify specify recording both elapsed interval and battery measurement resolution so a tiny observed battery variation is not mistaken for demonstrated ongoing standby use; compare synthetic observations at two measurement precisions.

## 2026-12-25

Source revision: Default branch `main` at [`97f5d3ed173c`](https://github.com/hrabanazviking/RuneForgeAI-ASUS-z13-Linux-Fixes/tree/97f5d3ed173cccc364b141c3f37ea9db5204c978); active.

1. In fixes/ethernet-r8152/NOTES.md Verify document a fixture-friendly event counter separating link flaps from initial attachment and planned disconnects; compare a synthetic log with one real flap and an intentional unplug.
2. In fixes/ethernet-r8152/NOTES.md Pitfall 1 show how to record whether a wired profile was intentionally restricted for a specific interface before proposing broad matching, preserving the original operator preference; check a worksheet with one intentional and one accidental binding.
3. In fixes/battery-charge-cap/NOTES.md Verify include a readback field for multiple batteries or non-BAT0 naming, reporting ambiguity rather than assuming a single device; check synthetic one-device and two-device samples.
4. In fixes/battery-charge-cap/NOTES.md Caveats record the policy verification as of the noted date separately from future charging-cycle behavior, so a successful configuration check is not misread as direct battery-longevity evidence; review a fabricated later measurement with no observed cycle.

## 2026-12-26

Source revision: Default branch `main` at [`97f5d3ed173c`](https://github.com/hrabanazviking/RuneForgeAI-ASUS-z13-Linux-Fixes/tree/97f5d3ed173cccc364b141c3f37ea9db5204c978); active.

1. In service-health-summary.sh record HTTP response status independently from connection reachability for the read-only service probes, avoiding a functioning network path being mislabeled as application health; compare stub successful and error statuses.
2. In service-health-summary.sh mark failed-unit lists as truncated when the display limit is exceeded and report a separate total when available, preserving an honest distinction between visible rows and measured backlog; use a mock eleven-row list.
3. In service-health-summary.sh distinguish unavailable user service-manager access from a user service being inactive, preventing false host verdicts; compare fixture output from an unavailable session and an inactive timer.
4. In service-health-summary.sh label the timestamp and age of the last selfcheck record separately from the present check time and display absence explicitly, improving diagnosis when data is stale; check synthetic fresh, old and missing records.

## 2026-12-27

Source revision: Default branch `main` at [`885c880730ab`](https://github.com/hrabanazviking/RuneForgeAI-ASUS-z13-Linux-Fixes/tree/885c880730ab1c386490286994230dc128605098); active.

1. In failed-unit-report.sh capture systemctl exit status separately from its line count, so a failed read does not appear to be zero failed units; check a mocked command returning a valid empty list versus unavailable output.
2. In failed-unit-report.sh use one captured system failed-unit snapshot for both summary and displayed rows, avoiding disagreement if unit state changes between two commands; test a changing stub result.
3. In failed-unit-report.sh append a complete report as a single bounded record under a local log-writer lock to reduce mixed reports when scheduled invocations overlap; check concurrent synthetic report text in a temporary file.
4. In failed-unit-report.sh distinguish no filter matches from the inspection command failing and record the number of suppressed known-noise entries, improving interpretability; test three fake output categories without running systemctl.

## 2026-12-28

Default branch `main` at [`0e5bdf297f86`](https://github.com/hrabanazviking/RuneForgeAI-ASUS-z13-Linux-Fixes/tree/0e5bdf297f86e1e3593cccdea5d4c02acdceb145); active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: Pinned source/document review; static, proposal only; cumulative SAGA_IDEAS.md checked.

1. Documentation proposal: in fixes/grub-flags/NOTES.md Verify record the independent functional evidence for wake and brightness behavior apart from `/proc/cmdline` configuration evidence; compare a mock correct-flags but failed wake result.
2. Documentation proposal: in fixes/grub-flags/NOTES.md Apply explicitly describe checking a pre-existing display-mask value before recommending changes, including the bitwise merge issue; review a fictional configuration carrying other display debugging bits, without editing a machine.
3. Documentation proposal: in fixes/grub-flags/NOTES.md Caveats add a read-only before/after idle-power evidence worksheet with elapsed sample interval and conditions, distinguishing the documented trade-off from a newly measured effect; check a mock worksheet.
4. Documentation proposal: in fixes/grub-flags/NOTES.md Verify separate bootloader visual check from kernel flag verification, since the GRUB graphics mode does not appear as the same runtime cmdline token; compare two mock proof records.
5. Documentation proposal: in fixes/grub-flags/NOTES.md Apply reorder the documented backup step before editing the source configuration, so the reference copy actually captures the prior state; inspect the resulting checklist ordering only.

Limitations: Documentation/contract proposals labeled, not code defects or executed tests.

## 2026-12-29

Default branch `main` at [`ec55f54d2af0`](https://github.com/hrabanazviking/RuneForgeAI-ASUS-z13-Linux-Fixes/tree/ec55f54d2af0da798129080ff9c0eb4bcc21642b); active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: Code: fixes/pytorch-gfx1151/torch-health.py; cumulative SAGA_IDEAS.md checked.

1. In fixes/pytorch-gfx1151/torch-health.py main set and record a reproducible fixture seed for the correctness-only probe, then use deterministic inputs to compare numeric regressions; test seed propagation with a fake torch adapter.
2. In main separate nonfinite result checks from maxdiff threshold, avoiding an invalid numeric probe being described only as wrong; simulate finite, NaN and infinity without GPU use.
3. In main check that the reported runtime is HIP and expected target identity before applying gfx1151-specific performance thresholds, labeling unsupported hardware separately; simulate CUDA-only and matching HIP metadata.
4. In main make performance thresholds a named versioned profile and report which one applies, avoiding a generic different device being graded against the same target; check mock profile selection.
5. In bench record total elapsed sample duration and number of iterations alongside derived TFLOPS so downstream comparisons can reject incomplete runs; check a fake timer.
6. In bench validate positive finite elapsed duration before division and emit an unavailable-rate diagnostic on invalid timing; check zero and normal fake intervals.
7. In main distinguish stress-loop stability from output-finiteness checks, recording whether numerical values remain finite rather than only completion; use small synthetic tensor stubs without actual GPU load.
8. In main separate measurement stages behind deliberate CLI choices so identity-only review can avoid running benchmarks; test argument routing with mocks, no live device operations.

Limitations: Static proposal-only inspection; no code executed, fewer than ten where warranted.


## 2026-12-30

Default branch `main` at [`7ad8b89fcd69`](https://github.com/hrabanazviking/RuneForgeAI-ASUS-z13-Linux-Fixes/tree/7ad8b89fcd69bfd3a507e78e45eaf8e14751295d); public, active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: Static sample: fixes/self-healing-reporting/failed-unit-report.sh, fixes/self-healing-reporting/service-health-summary.sh; cumulative SAGA_IDEAS.md reviewed; no execution.

1. **fixes/self-healing-reporting/failed-unit-report.sh log write** — Check log directory creation and final append status before printing wrote message.
   - Payoff: Avoid false report success on disk failure.
   - Check: Mock failed mkdir or append.
2. **fixes/self-healing-reporting/failed-unit-report.sh user failed filter** — Match known noise to exact unit-name field rather than entire row substring.
   - Payoff: Avoid suppressing unrelated failures.
   - Check: Mock failed-unit descriptions containing the noise label.
3. **fixes/self-healing-reporting/service-health-summary.sh service loop** — Emit normalized systemd state and exit status separately per service.
   - Payoff: Keep inactive versus unknown distinctions.
   - Check: Compare mock active, failed and unavailable states.
4. **fixes/self-healing-reporting/service-health-summary.sh ollama http** — Parse version JSON field with explicit invalid-response status rather than printing arbitrary body.
   - Payoff: Make report stable and meaningful for automated readers.
   - Check: Mock valid version and malformed response.
5. **fixes/self-healing-reporting/service-health-summary.sh exit 0** — Retain diagnostic mode but offer explicit machine-readable aggregate health state separate from script execution success.
   - Payoff: Allow monitoring without conflating script completion and service health.
   - Check: Mock all healthy and one unavailable service.

Coverage note: 5 substantive proposals supported by this sampled scope; no padding or runtime proof.



## 2026-12-31

Default branch `main` at [`14215de5d6f7`](https://github.com/hrabanazviking/RuneForgeAI-ASUS-z13-Linux-Fixes/tree/14215de5d6f7e9fb4b2400f40c968722020f4bbf); public, active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: bounded pinned-source sample and cumulative idea-ledger comparison. No execution.

1. **fixes/pytorch-gfx1151/torch-health.py main** — Emit distinct machine-readable numeric correctness and throughput verdicts rather than a single merged word.
   - Payoff: Supports comparing genuine numerical errors and performance regressions.
   - Check: Mock correct but slow device and wrong but fast device.
2. **fixes/pytorch-gfx1151/torch-health.py bench** — Record warmup count, matrix dtype and size with each result to make benchmark receipts reproducible.
   - Payoff: Avoid misleading comparisons across invocation settings.
   - Check: Compare two synthetic benchmark configurations.
3. **fixes/pytorch-gfx1151/torch-health.py main** — Validate actual backend identity before labeling a result gfx1151 ROCm.
   - Payoff: Makes reports portable without pretending other GPUs are equivalent.
   - Check: Mock ROCm, CUDA and absent backend metadata.
4. **fixes/battery-charge-cap/NOTES.md Verify** — Add a before/after verification record template including persistence across reboot separately from immediate readback.
   - Payoff: Improves clarity of the tested outcome.
   - Check: Review sample readbacks with conflicting values.

Coverage note: 4 qualifying public proposals; bounded sample, no code changes or tests executed.


## 2027-01-01

Default branch `main` at [`4ace9bbb8177`](https://github.com/hrabanazviking/RuneForgeAI-ASUS-z13-Linux-Fixes/tree/4ace9bbb8177623941a9405269fa69d6dc3345fc); public, active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: bounded pinned-source sample and cumulative idea-ledger comparison. No execution.

1. **fixes/power-thermal-watch/power-thermal-watch.sh sensor parsing** — Numeric validation: Emit unavailable fields for malformed readings before arithmetic rather than coercing to zero.
   - Payoff: Avoid false cold sensor interpretation.
   - Check: Mock absent, nonnumeric and zero input..
2. **fixes/power-thermal-watch/power-thermal-watch.sh hwmon_by_name** — Disambiguate device identity: Select target using explicit device identity when several devices report same driver name.
   - Payoff: Readings correspond to intended GPU.
   - Check: Mock two amdgpu hwmon nodes..
3. **fixes/power-thermal-watch/power-thermal-watch.sh sample timestamp** — Shared sample instant: Acquire one timestamp for sample and corresponding alerts.
   - Payoff: Simpler correlation of records.
   - Check: Mock boundary crossing clock..
4. **fixes/power-thermal-watch/power-thermal-watch.sh main log append** — Write outcome: Report failure if main sample cannot be written.
   - Payoff: Timer records missing monitoring.
   - Check: Mock readonly destination..
5. **fixes/power-thermal-watch/power-thermal-watch.sh threshold comparison** — Unknown alert status: Track unknown sensor availability separately from threshold not crossed.
   - Payoff: Missing telemetry never reads as temperature OK.
   - Check: Mock missing and below-threshold sensor..
6. **fixes/torch-health-timer/torch-health-daily.sh per-environment loop** — Bound output and timeout: Define finite duration per synthetic probe and retain bounded diagnostic output.
   - Payoff: Health report cannot stall indefinitely on test runner.
   - Check: Mock hung subprocess without GPU..
7. **fixes/torch-health-timer/torch-health-daily.sh missing venv** — Typed skip policy: Separate intentionally unconfigured optional environment from vanished configured environment.
   - Payoff: Health summary avoids false failure and false success.
   - Check: Mock configured missing and optional unset..
8. **fixes/torch-health-timer/torch-health-daily.sh final verdict** — Record coverage independently: Report total configured environments, executed probes and failures explicitly.
   - Payoff: All-skipped run cannot masquerade as validated.
   - Check: Mock two valid and one unavailable configured environment..
9. **fixes/home-snapshots/snapshot-home.sh retention pruning** — Prune result receipt: Record each mock retention outcome and mark incomplete cleanup visibly rather than hiding failure behind listing.
   - Payoff: Monitoring identifies retention backlog.
   - Check: Stub commands simulate failed retention action..
10. **fixes/home-snapshots/snapshot-home.sh creation phase** — Staged retention policy test: Extract pure retention selection using explicit manifest of regimen-owned snapshots and compare expected keep set before any delete routine is called.
   - Payoff: Protect unrelated recovery artifacts.
   - Check: Synthetic manifest with mixed unrelated and regimen entries..

Coverage note: 10 qualifying public proposals; bounded sample, no code changes or tests executed.
