"""Smoke test for tools/record_demo.py. Skipped without Chrome, or without gifski and ffmpeg."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RECORD = os.path.join(ROOT, "tools", "record_demo.py")
TEMPLATE = os.path.join(ROOT, "skills", "dramatic-dashboard-design", "templates", "board.html")

sys.path.insert(0, os.path.join(ROOT, "skills", "dramatic-dashboard-design", "scripts"))
import shoot  # noqa: E402

ENCODER = shutil.which("gifski") or shutil.which("ffmpeg")


@unittest.skipUnless(shoot.find_chrome() and ENCODER, "needs Chrome and gifski or ffmpeg")
class RecordDemoTests(unittest.TestCase):
    def test_records_clicks_into_an_animated_gif(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "demo.gif")
            r = subprocess.run([sys.executable, RECORD, TEMPLATE, "-o", out, "--width", "480", "--fps", "8",
                                "--steps", "wait:1200; click:.db-tm-tile; wait:600; key:Escape; wait:300"],
                               capture_output=True, text=True, timeout=180)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            with open(out, "rb") as fh:
                data = fh.read()
            self.assertTrue(data.startswith(b"GIF89a"))
            self.assertGreater(data.count(b"\x21\xf9\x04"), 10, "expected an animated GIF with many frames")

    def test_unknown_selector_fails_clearly(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, RECORD, TEMPLATE, "-o", os.path.join(d, "x.gif"), "--steps", "click:.no-such-thing"],
                               capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 1)
            self.assertIn("no element matches", r.stderr)


if __name__ == "__main__":
    unittest.main()
