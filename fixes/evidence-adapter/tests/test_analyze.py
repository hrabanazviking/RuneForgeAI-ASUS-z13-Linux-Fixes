import json, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from evidence_adapter.analyze import build_bundle, EventRing

FIX = os.path.join(os.path.dirname(__file__), "fixtures")
def bundle(name, reviewed=True):
    with open(os.path.join(FIX, name)) as fh:
        return build_bundle(fh.readlines(), {"kernel": "fixture"}, operator_reviewed=reviewed)

class Taxonomy(unittest.TestCase):
    def test_host_pressure(self): self.assertEqual(bundle("host_pressure.log")["classification"], "host_pressure")
    def test_cgroup(self): self.assertEqual(bundle("cgroup_boundary.log")["classification"], "cgroup_boundary")
    def test_quota(self): self.assertEqual(bundle("device_quota.log")["classification"], "device_quota")
    def test_wedge(self): self.assertEqual(bundle("driver_wedge.log")["classification"], "driver_scheduler_wedge")
    def test_gpu_lost(self): self.assertEqual(bundle("gpu_lost.log")["classification"], "gpu_lost_host_alive")
    def test_thermal(self): self.assertEqual(bundle("io_thermal.log")["classification"], "io_thermal")
    def test_churn_is_contributing_not_terminal(self):
        b = bundle("migration_churn.log")
        self.assertIn("migration_churn", b["contributing"]); self.assertNotEqual(b["classification"], "migration_churn")
    def test_greeter_distinct_from_restore_storm(self):
        g = bundle("greeter.log"); r = bundle("silence.log")
        self.assertEqual(g["classification"], "greeter_signature")
        self.assertIn("greeter_ring_timeout_loop", g["signatures"])
        self.assertNotIn("migration_churn", g["contributing"])
        self.assertNotEqual(r["classification"], "greeter_signature")
        self.assertNotIn("greeter_ring_timeout_loop", r["signatures"])
    def test_silence_is_undecidable(self):
        b = bundle("silence.log")
        self.assertEqual(b["classification"], "undecidable")
        self.assertIn("migration_churn", b["contributing"])
    def test_heartbeats_separate(self):
        b = bundle("driver_wedge.log")
        self.assertEqual(b["heartbeats"]["last_engine_heartbeat_monotonic_s"], 100.0)
        self.assertIsNone(b["heartbeats"]["last_sampler_heartbeat_monotonic_s"])
    def test_review_gate(self):
        self.assertFalse(bundle("silence.log", reviewed=False)["operator_reviewed"])
        self.assertIn("DRAFT", bundle("silence.log", reviewed=False)["export_status"])
        self.assertTrue(bundle("silence.log")["operator_reviewed"])
    def test_ring_bounded(self):
        r = EventRing(4)
        for i in range(10): r.append(kind="x")
        self.assertEqual(len(r.events()), 4); self.assertTrue(r.truncated)

if __name__ == "__main__": unittest.main()
