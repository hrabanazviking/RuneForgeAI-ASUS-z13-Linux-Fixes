"""Versioned, read-only evidence adapter for the ASUS Z13 (Strix Halo).

Schema version is carried in every manifest and incident bundle so
bundles captured under different stacks remain comparable (or are
explicitly marked incomparable) instead of being silently mixed.
"""
SCHEMA_VERSION = "1.0"
ADAPTER_VERSION = "1.0.0"
TAXONOMY = (
    "host_pressure",
    "cgroup_boundary",
    "device_quota",
    "migration_churn",
    "driver_scheduler_wedge",
    "gpu_lost_host_alive",
    "io_thermal",
    "greeter_signature",
    "undecidable",
)
