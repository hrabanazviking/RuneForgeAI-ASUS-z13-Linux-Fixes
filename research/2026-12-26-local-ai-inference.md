# Z13 Linux local AI inference briefing | 2026-12-26

**Prepared by Sága for RuneForgeAI**  
**Coverage:** 2026-12-20 through 2026-12-26 (Eastern time), with a December 19 boundary-day benchmark and older background explicitly marked.  
**Target:** ASUS ROG Flow Z13 (2025), Ryzen AI Max+ 395, Radeon 8060S / gfx1151 (Strix Halo), 128 GB unified LPDDR5X, Kubuntu. The installed kernel, Mesa, firmware, BIOS and ROCm versions on this particular machine were not independently inspected.

## Executive assessment

1. **P0 stability:** Linux 7.3.11 includes highly relevant APU/KFD memory-accounting work. Investigate its applicability before changing the production kernel. It is not proof that the Z13's reported SVM restore-worker lockups have been solved.
2. **P1 Vulkan:** Mesa 26.3.3 has a RADV GPU-hang correction; llama.cpp has a Vulkan BF16 flash-attention correction. Test separately with known-good rollback packages.
3. **P1 inference:** Independent measurements on the same APU show a strong case for Vulkan as a chat baseline, but neither Vulkan nor HIP wins every prefill workload. Benchmark both.
4. **P2 NPU:** FastFlowLM's open NPU engine and Gemma 4 speculative-decoding path warrant a small-model sidecar experiment, not a production migration.
5. **P2 model support:** vLLM and Ollama continue adding architectures and packaging changes; upstream ROCm support is not automatically gfx1151 qualification.

### Evidence vocabulary

- **A:** Exact Z13 Linux configuration independently measured with reproducible conditions. No new A-level measurement was established in this review.
- **B:** Same APU or GPU Linux measurement on another/unspecified chassis; measured by the cited author, not independently repeated by RuneForgeAI.
- **C:** Official upstream release, source or support documentation; target-specific performance unverified.
- **D:** Community patch, preview, self-reported result or hypothesis; qualification required.
- **N:** No relevant new result verified in this search; not proof none exists.

## 1. Kernel, ROCm and unified memory

### Linux 7.3.11 — 2026-12-23 — C, high priority

The upstream stable release is confirmed. Its review series includes an APU GTT limit correction so KFD's advertised pool does not exceed the smaller of the TTM and KFD system-memory ceilings, rounded to page boundaries. The series also addresses stale KFD context eviction/restore behavior across exec and additional KFD firmware reporting. The final changelog mirror corroborates the APU memory-accounting change. These are particularly pertinent to unified-memory admission accounting; the exec-related issue is a different failure mode from the reported SVM restore-worker stall.

Sources: [kernel.org](https://www.kernel.org/) (2026-12-23 release listing); [stable release announcement](https://lwn.net/Articles/1115829/) (2026-12-23); [stable review with patch details](https://kernelthread.org/t/20261221155105.993400613%40linuxfoundation.org?page=2) (2026-12-21); [final changelog mirror](https://www.opennet.ru/kernel/7.3.11.html) (2026-12-23). Older [7.3.10 review](https://kernelthread.org/t/20261216145342.712504757%40linuxfoundation.org?page=6) (2026-12-16) also addresses SVM access when a GPU has no acquired VM; check actual backport provenance before attributing behavior to it.

**Action:** inspect the installed distro kernel and corresponding source/changelog. Determine whether the APU pool bound is present in that package; compare reported GTT against practical allocations under capped workloads. Do not increase GTT or reduce reserve because of this patch. Keep the current working boot entry and a recovery method. Test one kernel change at a time on noncritical workloads; stop on GPU resets, page-fault storms, escalating restore-worker activity, or loss of responsiveness. No source reviewed proves a fix for svm_range_restore_work stalls on this Z13.

### ROCm Core SDK 10.2.0 — older, November 2026 documentation — C

AMD's current compatibility documentation explicitly lists Ryzen AI Max 300 / Radeon 8060S / gfx1151 and Ubuntu 26.04.1 GA 7.0 or Ubuntu 24.04.5 HWE 7.0 in its APU matrix. Verify the precise distro package combination and individual framework support before installing. A Kubuntu flavor using the corresponding Ubuntu base is a candidate, not separately certified by this evidence. SDK, HIP runtime, libraries and PyTorch wheels must be matched; do not assume a 10.1 vLLM image is interchangeable with a 10.2 native install.

Sources: [AMD compatibility matrix](https://rocm.docs.amd.com/en/latest/compatibility/compatibility-matrix.html), [10.2 release notes](https://rocm.docs.amd.com/en/latest/about/release-notes.html) (November 2026; exact publication day not established, checked 2026-12-26).

### Mesa 26.3.3 — 2026-12-21 — C

Official point release includes an EOP fence clearing change in RADV's ME path intended to prevent intermittent GPU hangs. The release implements Vulkan 1.4 subject to device capabilities. This is worth qualifying on a Vulkan inference workload, but the release notes do not establish a fix for KFD SVM restore stalls, or a speedup for 8060S. [Official release notes](https://docs.mesa3d.org/relnotes/26.3.3.html); [Phoronix coverage](https://www.phoronix.com/news/Mesa-26.3.3-Released) (2026-12-22).

### Firmware and ASUS BIOS — N

No new Z13-specific firmware or BIOS fix for the reported inference wedge was verified within the reporting window. Record current BIOS and linux-firmware package versions; do not flash firmware or change kernel parameters based on a generic Strix Halo claim. An older [community setup guide](https://github.com/sypherin/strix-halo-setup/blob/master/README.md) discusses MES and GTT-related field issues, but its machine-specific settings are not validated here.

## 2. Inference runtimes

| Runtime / development | Date | Evidence | Practical relevance |
|---|---|---|---|
| llama.cpp b13713, commit db5c038, PR #35710 | Dec 25 | C | Vulkan flash-attention BF16 type conversion fix; verify correctness on affected path. No target speed claim. |
| llama.cpp b13718 | Dec 26 | C | SYCL KV-row support; not a Radeon HIP/Vulkan performance change. The inspected b13713 build listing marks Ubuntu ROCm 10.0 artifact disabled; check each build, not just the release tag. |
| Lychee-Technology gfx1151 builds b13526–b13709 | Dec 20–25 | D | Project publishes Linux x86_64 ROCm 7.14.1/10.2.0 optimized builds; use as a comparison candidate, not upstream-certified performance. |
| Ollama v0.40.26 | Dec 24 | C | Linux amd64 ROCm artifact exists. No new gfx1151-specific throughput or stability claim verified. Earlier Qwen4 availability is not proof all quantizations or accelerated paths work on target. |
| LM Studio Bionic 1.2.9 | Dec 24 | C | Wayland visibility, Linux AppImage restart/update fixes, and upstream engine version labels. Useful for KDE and experiment reproducibility; not an inference kernel speedup. |
| vLLM v0.36.0 | Dec 25 | C | Qwen4 MoE support across ROCm/CUDA/XPU, official ROCm 10.1 wheel (Python 3.14) and container; exact APU kernel availability and quantization coverage not established. Data-center-specific support must not be transferred to gfx1151. |
| MLC LLM | older/current docs | C/N | AMD Vulkan/ROCm deployment documented. Requires compatible compiled model/runtime; not interchangeable with GGUF. No meaningful new target-specific release verified this week. |
| ONNX Runtime / MIGraphX | current docs | C/N | AMD ecosystem documentation lists gfx1151 for MIGraphX EP. No new dated target-specific release verified; upstream repository availability was reported problematic in November/December. Check package provenance, operator placement and CPU fallback. |
| FastFlowLM / Lemonade | Dec 12 onward; see below | C/D | NPU sidecar and GPU preview are useful alternatives for small model tasks. |

Sources: [llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases/), [Vulkan PR #35710](https://github.com/ggml-org/llama.cpp/pull/35710), [Lychee builds](https://github.com/Lychee-Technology/llama-cpp-for-strix-halo/releases), [Ollama v0.40.26](https://github.com/ollama/ollama/releases/tag/v0.40.26), [LM Studio release notes](https://lmstudio.ai/changelog/bionic-v1.2.9), [vLLM v0.36.0](https://github.com/vllm-project/vllm/releases/tag/v0.36.0), [MLC project](https://github.com/mlc-ai/mlc-llm), [MLC GPU setup](https://github.com/mlc-ai/mlc-llm/blob/main/docs/install/gpu.rst), [AMD ONNX Runtime integration](https://github.com/AMD-Ecosystem/ai-ecosystem/blob/develop/docs/inference/onnxruntime.rst), [ONNX repository availability discussion](https://github.com/onnx/onnx/issues/8842) (December 15 comment). Undated documentation checked 2026-12-26.

### Experimental Qwen4 Vulkan optimization — Dec 25 — D

A community developer reports about 40% improved prompt ingestion on Qwen 35B on a Ryzen 395 laptop with Vulkan/Linux; the author says some HIP work was merged upstream. Neither the detailed conditions nor the specific merged changes were established in this review. Treat as a source-code research lead, not a verified performance figure. [Post](https://www.reddit.com/r/StrixHalo/comments/1ysxu8w/optimizing_llama_for_qwen_4_on_strix_chips/) (2026-12-25); [branch](https://github.com/itsdestin/llama.cpp/tree/strix-halo-vulkan). Review the diff and run correctness tests before benchmarking.

### NPU developments — C/D

FastFlowLM's v1.0.15 (Dec 12, older baseline) added Qwen4 35B MoE vision and MiniCPM5 NPU models, and opened more of the NPU implementation. Current release notes report Gemma 4 E4B MTP variants with vendor-reported decode gains of 1.7–2.2x on selected math/code/tool workloads, plus an LFM3 1.7B speculative path. These are not independently confirmed on the Z13; exact date of that newer entry was not resolved in this pass, so do not count it as a proven weekly release. The GPU backend is explicitly preview. The Linux setup documentation is dated March 5, 2026 and specifies XDNA2, matching firmware, kernel and runtime. The AMD ecosystem describes Linux NPU support through FastFlowLM/Lemonade. This offers a potentially useful low-power sidecar for routing, extraction or background agent tasks, provided it does not starve the shared memory pool.

Sources: [FastFlowLM releases](https://github.com/ROCm/FastFlowLM/releases), [Linux setup](https://github.com/ROCm/FastFlowLM/blob/main/docs/docs/install_lin.md) (2026-03-05), [AMD Lemonade overview](https://www.amd.com/en/developer/resources/ai-pc-development-hub/lemonade.html), [open NPU backend coverage](https://www.phoronix.com/news/FastFlowLM-Fully-Open-Source) (December 2026).

## 3. Measured performance evidence

### Boundary-day measurement: Pondhouse Data, Dec 19 — B

Same APU and RAM capacity, different machine: Beelink GTR9 Pro, Ryzen AI Max+ 395, Radeon 8060S, 128 GiB LPDDR5X-8000, Omarchy/Arch, kernel 7.2.15-1-omarchy; llama.cpp container build b13499, commit 79513e8fb. Gemma 4 26B-A4B-it UD-Q4_K_M, 64K configured context, same tuned flags for comparison. Numbers below are reported by the authors (not run by RuneForgeAI).

| Backend | Single user decode tok/s | Four-user aggregate tok/s | Prefill 2,677 tok/s | Prefill 10,354 tok/s | Reported memory placement |
|---|---:|---:|---:|---:|---|
| Vulkan | 55.5–55.8 | 122.6–123.4 | 1420–1430 | 1679–1695 | 25.1 GiB VRAM |
| ROCm | 47.99 | 113.54 | 1433.7 | 1361.2 | 18.9 GiB GTT |
| ROCm + hipBLASLt | 48.64 | 115.95 | 1508.6 | 1365.4 | 18.9 GiB GTT |

Four-user aggregate is not single-user speed. Reported VRAM and GTT placements are not directly comparable total process memory measurements. The article separately reports enabling flash attention reduced memory from 27.2 to 24.5 GiB at 64K, increased 10,354-token prefill by 10.4%, and reduced short-prompt TTFT by 22.6% in its experiment. These are separate A/B comparisons, not additive improvements. Do not extrapolate to 1M context or Z13 thermal/power behavior. [Full methodology and benchmark](https://www.pondhouse-data.com/blog/strix-halo-llama-cpp-local-ai-tuning) (published and tested 2026-12-19).

### Smaller model comparison — B, older measurement surfaced recently

Upstream issue #34688 reports tests performed Nov 29, contrast added Dec 4: Ryzen AI Max+ 395/8060S, Ubuntu 26.04, kernel 7.0.0-44-generic, rootless Podman, llama.cpp build 12774 commit 171527522, Qwen3-0.6B Q8_0, three runs per workload, median, OpenAI-compatible completions. Chassis, RAM, and exact prompt lengths are not confirmed in the inspected excerpt.

| Backend | Prefill tok/s | Decode tok/s |
|---|---:|---:|
| HIP | 249.1 | 98.9 |
| Vulkan | 116.1 | 149.5 |

Here HIP wins prefill while Vulkan wins generation. The authors warn that insufficient device-node exposure can silently cause CPU execution. Confirm actual GPU offload through runtime logs and telemetry; passing appropriate nodes depends on the container configuration. [Issue and reproduction](https://github.com/ggml-org/llama.cpp/issues/34688). Do not compare these tiny-model numbers directly to Gemma 26B.

### Older correctness warning — D/B

A gfx1151 HIP issue documents incorrect logits when prompts exceed the microbatch, including long-context user reports; some users report a patch resolving the behavior. Current release status was not established, so add a regression test rather than assume every recent build is affected or fixed. [llama.cpp #28211](https://github.com/ggml-org/llama.cpp/issues/28211) (September 2026). Also note a community [known-good stack discussion](https://github.com/ggml-org/llama.cpp/discussions/20856) (March 22, 2026) differentiates single-stream generation from vLLM batched throughput and mentions GPU hangs in a benchmark path.

## 4. Safe test plan for Purpleraider

1. Capture baseline: uname -r; /etc/os-release; installed Mesa, firmware, ROCm and BIOS versions; rocminfo; vulkaninfo --summary; GPU memory counters where present; journalctl -k -b. Record exact engine hash, model file digest, context allocation, actual prompt length, KV type, flash attention, batch/ubatch, concurrent slots, power profile, GPU offload and actual backend. No privileged changes necessary for the initial inventory.
2. Retain known-good kernel boot option, runtime binary/container digest and distro package rollback path. Keep backups; do not run destructive tests or make simultaneous driver/firmware changes.
3. Compare current baseline and one candidate at a time. Begin with a small model and 4K context, progress to 16K/32K/64K only under a conservative admitted budget. Extend to 128K/262K/1M only after previous stages pass; do not deliberately saturate shared memory. Use Gemma 4 E4B and a larger known-good GGUF, keeping model and settings identical across backends.
4. Separate prefill rate, decode rate, TTFT, p50/p95 inter-token latency, single stream versus multi-user aggregate, output correctness, peak resident/allocated memory, GTT/VRAM, available host memory, PSI, swap activity, resets and KFD restore-worker warnings. Record temperatures and power where available. Repeat at least three times, report median and spread. Measure idle baseline and allocation cleanup after unload.
5. Test correctness with prompt lengths below, at and above n_ubatch, long retrieval, repeated load/unload and cancellation. Compare against known-good reference output or logits/perplexity with appropriate tolerances. Abort immediately for nonfinite logits, device lost, restore stalls, low memory reserve or sustained swap thrashing. Preserve logs including prior-boot journal after reboot if available.
6. Revert the changed component on any regression; distinguish crash, timeout, incorrect output and fallback. Do not assert a fix based solely on a successful short generation.

## 5. RuneForgeAI engineering implications

These are design proposals, not source changes or current repository-code audits.

### Ugla

- Keep quantized KV capability-gated until K and V layouts and both attention paths are actually supported. Earlier project status describes fp16-only cache and in-place YaRN K rerotation; current source was not inspected. Start with q8_0, add q4 only after correctness and long-context comparisons. Use block-size/metadata-aware accounting; do not treat quantization ratio as actual end-to-end memory savings.
- Separate backend prefill/decode measurements; expose real backend and fallback reasons in the doctor. Avoid cross-backend switching within a live session until state transfer and numerical behavior are proven.
- Revisit gated-delta and narrow-batch optimization only after profiling relevant model paths. Require reference logits, long-context and cancellation tests.
- Consider flash-attention workspace budgeting and batching policy, distinguishing throughput from interactive latency.

### Project Aesir

- Compare existing q8_0 KV implementation against Ugla's exact model layout and rotary conventions. Reuse only validated code/concepts; test packed size, scale handling, dequant error and YaRN extension. If cached K must rotate again, evaluate explicit dequantize/requantize or immutable positional representation with equivalence tests.
- Build a gfx1151 regression fixture for prompt length > microbatch, and a capability matrix keyed by hardware, runtime and quantization path. Keep CUDA/HIP/Vulkan capability claims separate.

### MimirAlloc

- Treat KFD/TTM reported pools as limits, not free physical RAM; unify physical accounting to avoid double-counting UMA pools. Use conservative minimum of independently applicable limits and calibrated host reserve, with hysteresis, admission reservations for KV/workspace growth, and fail-closed handling of missing/stale telemetry.
- Add a stress-free replay test for shrinking pool limits, concurrent admission, stale GPU telemetry, allocation failure, cleanup after cancellation and restore-worker warning storms. Circuit-break new allocations when warnings escalate; drain/cancel existing sessions safely rather than trigger repeated retries.
- Kernel 7.3.11 APU bound patch is a priority source-review target. The governor must remain protective even with corrected kernel accounting. No hard-coded new maximum is justified by the evidence.

## 6. Watchlist and decision gates

| Priority | Next action | Acceptance |
|---|---|---|
| P0 | Inspect distro kernel for APU GTT limit patch | Verified commit/backport and correct accounting under safe load |
| P0 | Establish SVM restore telemetry and conservative admission | No increasing restore warnings or responsiveness loss during capped repeated tests |
| P1 | Compare Mesa 26.3.3 and llama.cpp Vulkan correction separately | Correct output, no regressions, reproducible metrics with rollback |
| P1 | Compare HIP vs Vulkan on actual Z13 | Same workload, documented versions, split prefill/decode/latency results |
| P2 | Isolated FastFlowLM NPU sidecar trial | Confirm NPU placement, task quality, memory and energy cost |
| P2 | Evaluate vLLM 0.36.0 / Qwen4 and alternate formats | Explicit gfx1151 kernel and quantization support; no silent CPU fallback |

## Coverage limitations and archive policy

Research used upstream release notes, support documentation, a same-APU benchmark report, and community issue reports. It did not run hardware tests or verify the actual Z13's installed versions, all firmware commits, every runtime commit, or all old repository reports. No exact Z13 benchmark or direct SVM restore fix was established this week. Older items are labelled as background and may already exist in the November research archive. This report uses the repository's existing research directory, with a dated filename rather than introducing a separate tree. No code, settings, kernel, or firmware were changed. All recommendations require local qualification. 
