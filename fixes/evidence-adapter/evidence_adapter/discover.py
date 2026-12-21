#!/usr/bin/env python3
"""discover: read-only detection of the Z13 platform evidence surface.

READ-ONLY BY CONSTRUCTION: this module only reads files and runs
read-only version/identity commands. It contains no write path to
/sys, /proc/sys, boot configuration, or service state, and it never
applies the historical kernel parameters it reports: the values of
amdgpu.gttsize / ttm.pages_limit found on the boot cmdline are
REPORTED as historical, kernel-version-specific settings, never
written anywhere. The only file this tool ever creates is the
manifest output the operator explicitly names on the command line
(or stdout when no output is named).

Every probe is root-parameterised (``root=``) so the same code can be
run against a fixture tree in tests and against ``/`` on the machine.
Missing or unreadable sources are reported as absent/unknown, never
assumed and never zero-filled (study: missing telemetry is unknown,
not zero).
"""
import json
import os
import platform
import re
import subprocess
import sys
import time

from . import SCHEMA_VERSION, ADAPTER_VERSION

# Read-only commands only: identity/version queries. No command here
# takes a flag that changes system state.
VERSION_COMMANDS = {
    "mesa_dpkg": ["dpkg-query", "-W", "-f=${Version}", "libgl1-mesa-dri"],
    "rocm_rocminfo_dpkg": ["dpkg-query", "-W", "-f=${Version}", "rocminfo"],
    "flm": ["flm", "--version"],
    "vulkan_summary": ["vulkaninfo", "--summary"],
}


def _read(root, rel, limit=65536):
    """Read a text file under root; None when absent/unreadable."""
    try:
        with open(os.path.join(root, rel.lstrip("/")), "r",
                  encoding="utf-8", errors="replace") as fh:
            return fh.read(limit)
    except OSError:
        return None


def _exists(root, rel):
    return os.path.exists(os.path.join(root, rel.lstrip("/")))


def _run(argv, timeout=15):
    """Run a read-only command; return stdout text or None."""
    try:
        out = subprocess.run(argv, capture_output=True, text=True,
                             timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout if out.returncode == 0 else (out.stdout or None)


def _kv(text):
    out = {}
    if text:
        for line in text.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                out[k.strip()] = v.strip()
    return out


def discover_drm(root="/"):
    """Detect DRM devices by PCI id + bound driver (sysfs only)."""
    devices = []
    drm_dir = os.path.join(root, "sys/class/drm")
    try:
        names = sorted(os.listdir(drm_dir))
    except OSError:
        return devices
    for name in names:
        if not re.fullmatch(r"card\d+", name):
            continue
        base = os.path.join("sys/class/drm", name, "device")
        vendor = _read(root, base + "/vendor")
        device = _read(root, base + "/device")
        driver = None
        link = os.path.join(root, base.lstrip("/"), "driver")
        try:
            driver = os.path.basename(os.readlink(link))
        except OSError:
            pass
        uevent = _kv(_read(root, base + "/uevent"))
        mem = {}
        for key, fname in (("vram_total_bytes", "mem_info_vram_total"),
                           ("vram_used_bytes", "mem_info_vram_used"),
                           ("vis_vram_total_bytes", "mem_info_vis_vram_total"),
                           ("gtt_total_bytes", "mem_info_gtt_total"),
                           ("gtt_used_bytes", "mem_info_gtt_used")):
            raw = _read(root, base + "/" + fname)
            mem[key] = int(raw.strip()) if raw and raw.strip().isdigit() else None
        devices.append({
            "node": name,
            "vendor_id": vendor.strip() if vendor else None,
            "device_id": device.strip() if device else None,
            "pci_slot": uevent.get("PCI_SLOT_NAME"),
            "driver": driver,
            "memory_counters": mem,
            "memory_counters_note": ("sysfs aggregate counters only; they do "
                                     "not prove exact KFD-resident bytes"),
        })
    return devices


def discover_host(root="/"):
    meminfo = _kv(_read(root, "proc/meminfo"))
    def kib(key):
        raw = meminfo.get(key, "")
        m = re.match(r"(\d+)", raw)
        return int(m.group(1)) * 1024 if m else None
    psi = {}
    for res in ("memory", "io", "cpu"):
        raw = _read(root, f"proc/pressure/{res}")
        entry = {}
        if raw:
            for line in raw.splitlines():
                parts = line.split()
                if parts:
                    entry[parts[0]] = dict(p.split("=", 1) for p in parts[1:]
                                           if "=" in p)
        psi[res] = entry or None
    return {
        "mem_total_bytes": kib("MemTotal"),
        "mem_available_bytes": kib("MemAvailable"),
        "mem_free_bytes": kib("MemFree"),
        "swap_total_bytes": kib("SwapTotal"),
        "swap_free_bytes": kib("SwapFree"),
        "unevictable_bytes": kib("Unevictable"),
        "mlocked_bytes": kib("Mlocked"),
        "shmem_bytes": kib("Shmem"),
        "psi": psi,
        "page_size_bytes": os.sysconf("SC_PAGE_SIZE") if hasattr(os, "sysconf") else None,
    }


def discover_cgroup(root="/", proc_root=None):
    """Cgroup v2 pressure for the calling process (read-only)."""
    proc = proc_root if proc_root is not None else root
    cg_rel = None
    raw = _read(proc, "proc/self/cgroup")
    if raw:
        for line in raw.splitlines():
            parts = line.split(":", 2)
            if len(parts) == 3 and parts[0] == "0":
                cg_rel = parts[2]
    out = {"cgroup_path": cg_rel, "present": False}
    if cg_rel is None:
        return out
    base = os.path.join("sys/fs/cgroup", cg_rel.lstrip("/"))
    files = ("memory.current", "memory.peak", "memory.events.local",
             "memory.pressure", "memory.swap.current", "memory.swap.max",
             "memory.high", "memory.max", "dmem.current", "dmem.capacity")
    found = {}
    for fname in files:
        raw = _read(root, os.path.join(base, fname))
        found[fname] = raw.strip() if raw is not None else None
    out["present"] = any(v is not None for v in found.values())
    out["files"] = found
    events = {}
    for line in (found.get("memory.events.local") or "").splitlines():
        parts = line.split()
        if len(parts) == 2:
            events[parts[0]] = parts[1]
    out["memory_events_local"] = {
        k: (int(v) if v.isdigit() else v)
        for k, v in events.items()
        if k in ("low", "high", "max", "oom", "oom_kill", "oom_group_kill")
    }
    out["dmem_note"] = ("dmem presence is probed, never assumed: generic "
                        "kernel support does not establish AMD coverage or "
                        "KFD charge completeness")
    return out


def discover_telemetry(root="/"):
    """Probe which of the study's sensor sources exist on this machine."""
    probes = {}
    drm = discover_drm(root)
    dev_base = None
    if drm:
        dev_base = os.path.join("sys/class/drm", drm[0]["node"], "device")
    probes["drm_fdinfo"] = {
        "present": _exists(root, "proc/self/fdinfo"),
        "note": "per-client DRM counters live in each process's fdinfo; "
                "absent keys in an entry mean unsupported, not zero",
    }
    probes["amdgpu_sysfs_counters"] = {
        "present": bool(dev_base and _exists(root, dev_base + "/mem_info_gtt_total")),
        "files": {f: bool(dev_base and _exists(root, dev_base + "/" + f))
                  for f in ("mem_info_vram_total", "mem_info_vram_used",
                            "mem_info_vis_vram_total", "mem_info_gtt_total",
                            "mem_info_gtt_used")},
    }
    probes["kfd_smi"] = {
        "present": _exists(root, "dev/kfd"),
        "device_node": "/dev/kfd" if _exists(root, "dev/kfd") else None,
        "note": "node presence only; ABI support/privacy/access is not "
                "assumed and no ioctl is issued by this adapter",
    }
    probes["dmem_cgroup"] = {
        "present": _exists(root, "sys/fs/cgroup/dmem.capacity") or
                   _exists(root, "sys/fs/cgroup/dmem.current"),
    }
    probes["pstore"] = {"present": _exists(root, "sys/fs/pstore"),
                        "readable": None}
    try:
        os.listdir(os.path.join(root, "sys/fs/pstore"))
        probes["pstore"]["readable"] = True
    except OSError:
        probes["pstore"]["readable"] = False
    probes["rocm_tree"] = {"present": _exists(root, "opt/rocm")}
    probes["hipconfig_on_path"] = {
        "present": any(os.path.exists(os.path.join(p, "hipconfig"))
                       for p in os.environ.get("PATH", "").split(os.pathsep)),
    }
    return probes


def discover_manifest(root="/", run_commands=True):
    cmdline_raw = _read(root, "proc/cmdline") or ""
    cmdline = cmdline_raw.split()
    historical = {}
    for token in cmdline:
        if token.startswith("amdgpu.gttsize=") or token.startswith("ttm.pages_limit="):
            key, val = token.split("=", 1)
            historical[key] = val
    versions = {}
    if run_commands:
        for name, argv in VERSION_COMMANDS.items():
            val = (_run(argv) or "").strip()
            # dpkg-query can print a multi-arch version twice back to
            # back; collapse an exact doubled string.
            if len(val) % 2 == 0 and val[: len(val) // 2] == val[len(val) // 2:]:
                val = val[: len(val) // 2]
            versions[name] = val or None
        vulk = versions.pop("vulkan_summary", None)
        if vulk:
            m = re.search(r"driverInfo\s*=\s*(.+)", vulk)
            versions["radv_driver_info"] = m.group(1).strip() if m else None
            m = re.search(r"deviceName\s*=\s*(.+)", vulk)
            versions["vulkan_device_name"] = m.group(1).strip() if m else None
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "adapter": {"name": "z13-evidence-adapter/discover",
                    "version": ADAPTER_VERSION},
        "collected_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "monotonic_s": time.clock_gettime(time.CLOCK_MONOTONIC),
        "hostname": platform.node() or None,
        "os_release": _kv(_read(root, "etc/os-release")),
        "kernel": {
            "release": (_read(root, "proc/sys/kernel/osrelease") or "").strip() or None,
            "version": (_read(root, "proc/version") or "").strip() or None,
            "boot_id": (_read(root, "proc/sys/kernel/random/boot_id") or "").strip() or None,
        },
        "firmware": {
            "bios_version": (_read(root, "sys/class/dmi/id/bios_version") or "").strip() or None,
            "bios_date": (_read(root, "sys/class/dmi/id/bios_date") or "").strip() or None,
            "bios_vendor": (_read(root, "sys/class/dmi/id/bios_vendor") or "").strip() or None,
            "product_name": (_read(root, "sys/class/dmi/id/product_name") or "").strip() or None,
            "board_name": (_read(root, "sys/class/dmi/id/board_name") or "").strip() or None,
        },
        "boot_cmdline": cmdline,
        "historical_kernel_params": {
            "values": historical,
            "warning": ("Kernel-version-specific historical settings "
                        "REPORTED ONLY by this adapter. They are never "
                        "silently applied; changing them is an operator "
                        "decision outside this tool."),
        },
        "drm_devices": discover_drm(root),
        "host_memory": discover_host(root),
        "cgroup": discover_cgroup(root),
        "telemetry": discover_telemetry(root),
        "userspace_versions": versions,
    }
    return manifest


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    root = "/"
    out_path = None
    i = 0
    while i < len(argv):
        if argv[i] == "--root" and i + 1 < len(argv):
            root = argv[i + 1]; i += 2
        elif argv[i] == "--output" and i + 1 < len(argv):
            out_path = argv[i + 1]; i += 2
        else:
            i += 1
    text = json.dumps(discover_manifest(root=root), indent=2, sort_keys=True)
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
