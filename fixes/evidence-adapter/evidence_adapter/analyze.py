#!/usr/bin/env python3
"""analyze: classify kernel events from an operator-supplied journal.

The operator supplies the journal window (a file: `journalctl -o
short-monotonic` / `-o export` text, or plain syslog-style lines).
This module is operator-run tooling: it never runs as a service,
never reads the live journal itself, and never changes any system
setting.

Classification vocabulary is the study's platform-chapter taxonomy.
Two signatures are kept structurally separate, as the study requires:

* the GREETER signature (ring gfx timeout whose named faulting
  process is the SDDM greeter) -- its own signature class, NOT a
  diagnosis of the later KFD worker stalls;
* the RESTORE-STORM signature (svm_range_restore_work /
  amdgpu_amdkfd_restore_userptr_worker workqueue hog warnings) --
  migration churn, contributing evidence, never by itself a terminal
  mechanism.

A window that ends in silence (no terminal signature and no clean
shutdown marker) classifies as ``undecidable`` -- never a guessed
class. Contributing evidence is reported separately from the
terminal classification.

Heartbeat model: every event may carry a heartbeat kind --
``engine`` (last successful GPU/engine progress marker, e.g. a fence
signalled / ring reset succeeded line) or ``sampler`` (a userspace
sampler/watchdog heartbeat line). The bundle reports the last of
each separately; a live sampler heartbeat never stands in for engine
progress.
"""
import json
import re
import sys
import time

from . import SCHEMA_VERSION, ADAPTER_VERSION

MAX_EVENTS_DEFAULT = 4096          # bounded ring capacity
MAX_LINE_BYTES = 8192              # size-limited journaling

# Preallocated event record shape (fixed keys; the ring is allocated
# at capacity up front and reused, so an OOM / mapping / driver-stall
# burst cannot force allocation at record time).
EVENT_KEYS = ("seq", "monotonic_s", "wall", "kind", "heartbeat",
              "process", "detail")

MONO_RE = re.compile(r"^\s*\[?\s*(\d+\.\d+)\]?\s*(.*)$")
EXPORT_TS_RE = re.compile(r"^__MONOTONIC_TIMESTAMP=(\d+)\s*$")
KERNEL_PREFIXES = ("kernel:", "kernel ", "[drm]", "amdgpu")


class EventRing:
    """Bounded, preallocated ring of event records."""

    def __init__(self, capacity=MAX_EVENTS_DEFAULT):
        self.capacity = capacity
        self._slots = [dict.fromkeys(EVENT_KEYS) for _ in range(capacity)]
        self._head = 0
        self.total_seen = 0

    def append(self, **fields):
        slot = self._slots[self._head % self.capacity]
        for key in EVENT_KEYS:
            slot[key] = fields.get(key)
        slot["seq"] = self.total_seen
        self._head += 1
        self.total_seen += 1

    def events(self):
        n = min(self.total_seen, self.capacity)
        start = (self._head - n) % self.capacity
        return [dict(self._slots[(start + i) % self.capacity]) for i in range(n)]

    @property
    def truncated(self):
        return self.total_seen > self.capacity


# Signal bundles (study platform chapter). Each rule: (kind, regex,
# taxonomy class or None, role) role is terminal|contributing|signature.
RULES = (
    ("oom_global", re.compile(r"Out of memory: Killed process|oom-kill:.*constraint=CONSTRAINT_NONE", re.I), "host_pressure", "terminal"),
    ("oom_cgroup", re.compile(r"Memory cgroup out of memory|oom_kill.*memory cgroup|constraint=CONSTRAINT_MEMCG", re.I), "cgroup_boundary", "terminal"),
    ("cgroup_max_event", re.compile(r"memory\.events.*\bmax\b|memory max reached|memory\.max.*exceeded", re.I), "cgroup_boundary", "contributing"),
    ("alloc_failure", re.compile(r"page allocation failure|allocation failure.*amdgpu|GTT.*(exhaust|no space)|-ENOMEM.*amdgpu", re.I), "device_quota", "terminal"),
    ("restore_storm", re.compile(r"(svm_range_restore_work|svm_range_deferred_list_work|amdgpu_amdkfd_restore_userptr_worker).*hogged CPU", re.I), "migration_churn", "contributing"),
    ("kfd_evict_restore", re.compile(r"kfd.*(evict|restore).*queue|evict.*restore.*burst", re.I), "migration_churn", "contributing"),
    ("ring_timeout", re.compile(r"ring \S+ timeout", re.I), "driver_scheduler_wedge", "terminal"),
    ("fence_timeout", re.compile(r"fence.*(timeout|timed out)|timed out waiting.*fence", re.I), "driver_scheduler_wedge", "terminal"),
    ("vm_fault", re.compile(r"VM fault|GPUVM fault|fault.*GPUVM", re.I), "driver_scheduler_wedge", "terminal"),
    ("mes_failure", re.compile(r"MES.*(fail|timeout|hang)", re.I), "driver_scheduler_wedge", "terminal"),
    ("gpu_reset", re.compile(r"GPU reset|device wedged|amdgpu.*reset (begun|succeeded)", re.I), "driver_scheduler_wedge", "contributing"),
    ("device_lost", re.compile(r"device lost|DEVICE_LOST|VK_ERROR_DEVICE_LOST", re.I), "gpu_lost_host_alive", "terminal"),
    ("thermal", re.compile(r"thermal.*(throttl|critical|trip)|throttl.*thermal|temperature.*above threshold", re.I), "io_thermal", "terminal"),
    ("mce_aer", re.compile(r"Machine Check|mce:|PCIe AER|Hardware Error", re.I), "io_thermal", "terminal"),
    ("io_stall", re.compile(r"hung task.*(io|block)|I/O.*stall|nvme.*timeout", re.I), "io_thermal", "contributing"),
    ("hung_task", re.compile(r"INFO: task \S+ blocked for more than", re.I), "driver_scheduler_wedge", "contributing"),
    ("panic", re.compile(r"Kernel panic|BUG: unable to handle", re.I), None, "terminal"),
)
GREETER_PROC_RE = re.compile(r"[Pp]rocess\s+(sddm-greeter\S*)")
PROCESS_RE = re.compile(r"[Pp]rocess\s+(\S+)")
ENGINE_HEARTBEAT_RE = re.compile(r"fence.*signalled|ring \S+ reset succeeded|engine heartbeat", re.I)
SAMPLER_HEARTBEAT_RE = re.compile(r"sampler heartbeat|watchdog heartbeat|sampler.*alive", re.I)
CLEAN_SHUTDOWN_RE = re.compile(r"Reached target (Shutdown|Reboot|Power-Off)|shutdown\.target|reboot\.target", re.I)


def parse_lines(lines, capacity=MAX_EVENTS_DEFAULT):
    """Parse journal text lines into (EventRing, meta)."""
    ring = EventRing(capacity)
    meta = {"clean_shutdown": False, "lines": 0, "last_monotonic_s": None}
    pending_mono = None
    for raw in lines:
        line = raw.rstrip("\n")[:MAX_LINE_BYTES]
        meta["lines"] += 1
        m = EXPORT_TS_RE.match(line)
        if m:
            pending_mono = int(m.group(1)) / 1_000_000.0
            continue
        mono = pending_mono
        text = line
        mm = MONO_RE.match(line)
        if mm and ("[" in line[:12] or line.lstrip().startswith("[")):
            mono = float(mm.group(1))
            text = mm.group(2)
        pending_mono = None
        if mono is not None:
            meta["last_monotonic_s"] = mono
        if CLEAN_SHUTDOWN_RE.search(text):
            meta["clean_shutdown"] = True
        heartbeat = None
        if ENGINE_HEARTBEAT_RE.search(text):
            heartbeat = "engine"
        elif SAMPLER_HEARTBEAT_RE.search(text):
            heartbeat = "sampler"
        matched = False
        for kind, rx, _cls, _role in RULES:
            if rx.search(text):
                proc = None
                pm = PROCESS_RE.search(text)
                if pm:
                    proc = pm.group(1)
                ring.append(monotonic_s=mono, wall=None, kind=kind,
                            heartbeat=heartbeat, process=proc,
                            detail=text.strip()[:512])
                matched = True
        if not matched:
            pm = PROCESS_RE.search(text)
            if pm:
                ring.append(monotonic_s=mono, wall=None,
                            kind="process_attribution", heartbeat=heartbeat,
                            process=pm.group(1), detail=text.strip()[:512])
                matched = True
        if heartbeat and not matched:
            ring.append(monotonic_s=mono, wall=None,
                        kind="heartbeat_" + heartbeat, heartbeat=heartbeat,
                        process=None, detail=text.strip()[:512])
    return ring, meta


def classify(ring, meta):
    """Return (classification, contributing, signatures, rationale)."""
    events = ring.events()
    kinds = [e["kind"] for e in events]
    signatures = []
    contributing = []
    # Greeter signature: a ring timeout naming the greeter process.
    greeter = [e for e in events if e["kind"] == "ring_timeout"
               and e.get("process") and "sddm-greeter" in e["process"]]
    if not greeter and any(k == "ring_timeout" for k in kinds):
        # Real journal shape: the faulting process is named on the line
        # AFTER the timeout (see greeter-gpu-wedge/NOTES.md evidence).
        greeter = [e for e in events
                   if e["kind"] == "process_attribution"
                   and e.get("process") and "sddm-greeter" in e["process"]]
    if greeter:
        signatures.append("greeter_ring_timeout_loop")
    if any(k == "restore_storm" or k == "kfd_evict_restore" for k in kinds):
        contributing.append("migration_churn")
    if any(k == "cgroup_max_event" for k in kinds):
        contributing.append("cgroup_boundary")
    if any(k == "gpu_reset" for k in kinds):
        contributing.append("driver_scheduler_wedge")
    if any(k == "hung_task" for k in kinds):
        contributing.append("driver_scheduler_wedge")
    contributing = sorted(set(contributing))

    terminal = None
    rationale = []
    # Precedence: explicit terminal signatures, greeter kept distinct.
    if "oom_cgroup" in kinds:
        terminal = "cgroup_boundary"
    elif "oom_global" in kinds:
        terminal = "host_pressure"
    elif "device_lost" in kinds and meta.get("clean_shutdown") is False:
        # Device lost counts as its own class only while the host kept
        # logging afterwards (a later sampler heartbeat proves it).
        lost_idx = max(i for i, k in enumerate(kinds) if k == "device_lost")
        later_sampler = any(e.get("heartbeat") == "sampler"
                            for e in events[lost_idx + 1:])
        terminal = "gpu_lost_host_alive" if later_sampler else "driver_scheduler_wedge"
    elif "alloc_failure" in kinds:
        terminal = "device_quota"
    elif any(k in kinds for k in ("thermal", "mce_aer")):
        terminal = "io_thermal"
    elif greeter:
        terminal = "greeter_signature"
        rationale.append("greeter signature is its own class; it is NOT "
                         "evidence for the KFD restore-storm stalls")
    elif any(k in kinds for k in ("ring_timeout", "fence_timeout",
                                  "vm_fault", "mes_failure")):
        terminal = "driver_scheduler_wedge"
    elif "panic" in kinds:
        terminal = "undecidable"
        rationale.append("panic present but outside the study taxonomy "
                         "bundles; recorded, not forced into a class")

    if terminal is None:
        if meta.get("clean_shutdown"):
            return "undecidable", contributing, signatures, \
                ["window ends with a clean shutdown marker; no incident"]
        return "undecidable", contributing, signatures, \
            ["silence-terminated window: no terminal signature in the "
             "retained journal; the terminal mechanism cannot be decided "
             "from this evidence and is not guessed"]
    return terminal, contributing, signatures, rationale


def build_bundle(lines, comparability, operator_reviewed=False,
                 capacity=MAX_EVENTS_DEFAULT):
    ring, meta = parse_lines(lines, capacity=capacity)
    classification, contributing, signatures, rationale = classify(ring, meta)
    events = ring.events()
    last_engine = None
    last_sampler = None
    for e in events:
        if e.get("heartbeat") == "engine":
            last_engine = e.get("monotonic_s")
        if e.get("heartbeat") == "sampler":
            last_sampler = e.get("monotonic_s")
    bundle = {
        "schema_version": SCHEMA_VERSION,
        "adapter": {"name": "z13-evidence-adapter/analyze",
                    "version": ADAPTER_VERSION},
        "exported_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "operator_reviewed": bool(operator_reviewed),
        "export_status": ("operator-reviewed" if operator_reviewed
                          else "DRAFT - not exportable until operator review"),
        "comparability_manifest": comparability,
        "classification": classification,
        "contributing": contributing,
        "signatures": signatures,
        "rationale": rationale,
        "heartbeats": {
            "last_engine_heartbeat_monotonic_s": last_engine,
            "last_sampler_heartbeat_monotonic_s": last_sampler,
            "note": ("engine and sampler heartbeats are reported "
                     "separately; sampler liveness never substitutes "
                     "for engine progress"),
        },
        "window": {"lines": meta["lines"],
                   "clean_shutdown": meta["clean_shutdown"],
                   "last_monotonic_s": meta["last_monotonic_s"],
                   "events_seen": ring.total_seen,
                   "events_retained": len(events),
                   "ring_truncated": ring.truncated},
        "events": events,
    }
    return bundle


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    path = None
    out_path = None
    reviewed = False
    comparability = {}
    i = 0
    while i < len(argv):
        if argv[i] == "--operator-reviewed":
            reviewed = True; i += 1
        elif argv[i] == "--comparability" and i + 1 < len(argv):
            with open(argv[i + 1], "r", encoding="utf-8") as fh:
                comparability = json.load(fh)
            i += 2
        elif argv[i] == "--output" and i + 1 < len(argv):
            out_path = argv[i + 1]; i += 2
        elif not argv[i].startswith("--"):
            path = argv[i]; i += 1
        else:
            i += 1
    if not path:
        print("usage: analyze.py JOURNAL_FILE [--operator-reviewed] "
              "[--comparability MANIFEST.json] [--output BUNDLE.json]",
              file=sys.stderr)
        return 2
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        lines = fh.readlines()
    bundle = build_bundle(lines, comparability, operator_reviewed=reviewed)
    text = json.dumps(bundle, indent=2, sort_keys=True)
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
