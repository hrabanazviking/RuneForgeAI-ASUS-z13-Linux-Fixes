# evidence-adapter — versioned, read-only evidence adapter (Strix study Slice E2)

**Status: implemented 2026-12-21. Operator-run tooling only — not a
service, not a daemon, nothing here is installed or applied.**

## What this is

The Strix memory-stability study asked this repo for *a versioned
evidence adapter, not another kernel knob preset*: read-only
`discover` and `analyze` modules that detect the platform, classify
kernel events, and export an explicit operator-reviewed incident
bundle plus a comparability manifest.

- `evidence_adapter/discover.py` — detects the DRM device by PCI id
  and bound driver, firmware / kernel / boot ID, actual VRAM/GTT
  sysfs counters, host memory + PSI pressure, the calling process's
  cgroup v2 memory files, and telemetry availability (DRM fdinfo,
  amdgpu sysfs counters, KFD node, dmem cgroup files, pstore, ROCm
  tree). Every value is read; missing telemetry is reported absent,
  never assumed and never zero-filled. Output is a JSON manifest
  carrying `schema_version`.
- `evidence_adapter/analyze.py` — takes a journal window **the
  operator supplies as a file** and classifies kernel events into
  the study taxonomy: host pressure, cgroup boundary, device quota,
  migration churn, driver/scheduler wedge, GPU lost (host alive),
  I/O-thermal — plus two deliberately separate signatures (below).
  Events sit in a bounded, preallocated ring aligned on monotonic
  time; engine heartbeats and sampler heartbeats are tracked and
  reported separately. The exported bundle carries a comparability
  manifest (the discover manifest of the capturing machine) and is
  a non-exportable DRAFT until `--operator-reviewed` is given.

## The two signatures that must never be conflated

- **Greeter signature** (`greeter-gpu-wedge/`): a `ring gfx_0.0.0
  timeout` loop whose named faulting process is `sddm-greeter-qt`.
  It classifies as `greeter_signature`. It is **not** a diagnosis of
  the KFD worker stalls.
- **Restore storm**: `svm_range_restore_work` /
  `amdgpu_amdkfd_restore_userptr_worker` workqueue hog warnings.
  Classified as *contributing* `migration_churn`, never by itself a
  terminal mechanism.

A window that ends in silence — ordinary traffic, then nothing, no
terminal signature — classifies as **`undecidable`**. That is the
shape of all four retained purpleraider crashes (2026-12-18 ×3,
2026-12-20 ×1); the adapter refuses to guess a class for them.

## ⚠ Historical kernel parameters — reported, never applied

`ttm.pages_limit` and `amdgpu.gttsize` (see
`../unified-memory-params/`) are kernel-version-specific historical
settings. Discover *reports* the values found on the boot cmdline,
labelled with that warning. The adapter is read-only **by
construction**: the only file it can create is the manifest/bundle
output the operator explicitly names; there is no write path to
`/sys`, `/proc/sys`, boot configuration, or service state anywhere
in the code, and a fixture test
(`tests/test_readonly_construction.py`) enforces that.

## Run it

```sh
cd fixes/evidence-adapter
python3 -m evidence_adapter discover --output manifest.json
journalctl -b -1 -o short-monotonic > window.log   # operator's own export
python3 -m evidence_adapter analyze window.log \
    --comparability manifest.json --operator-reviewed \
    --output incident-bundle.json
python3 -m unittest discover -s tests
```

Stdlib only. No installation, no service unit, no timer.
