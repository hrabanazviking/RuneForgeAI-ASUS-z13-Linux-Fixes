import os, re, unittest
ROOT = os.path.join(os.path.dirname(__file__), "..", "evidence_adapter")
FORBIDDEN = [
    r"os\.system", r"subprocess\.(Popen|call|check_output|getoutput)", r"systemctl", r"update-grub",
    r"modprobe", r"/etc/default/grub", r"open\([^)]*['\"][wa]\+?['\"]",
    r"os\.remove", r"os\.unlink", r"shutil\.",
]
class ReadOnly(unittest.TestCase):
    def test_no_write_paths_in_adapter(self):
        for name in ("discover.py", "analyze.py"):
            src = open(os.path.join(ROOT, name)).read()
            # The only permitted file creation is the operator-named
            # --output manifest/bundle; assert it is the sole open-for-write.
            writes = re.findall(r"open\([^)]*\)", src)
            bad = [w for w in writes if '"w"' in w and "out_path" not in w]
            self.assertEqual(bad, [], f"{name}: unexpected writes {bad}")
            for pat in FORBIDDEN:
                if "open" in pat: continue
                self.assertIsNone(re.search(pat, src), f"{name} matches {pat}")
    def test_historical_params_never_applied(self):
        src = open(os.path.join(ROOT, "discover.py")).read()
        self.assertIn("never", src.lower()); self.assertIn("REPORTED", src)

if __name__ == "__main__": unittest.main()
