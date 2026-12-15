"""Every gallery example must pass the skill's own audit and layout check."""
import glob
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPTS = os.path.join(ROOT, "skills", "dramatic-dashboard-design", "scripts")
AUDIT = os.path.join(SCRIPTS, "drama_audit.py")
SHOOT = os.path.join(SCRIPTS, "shoot.py")
BOARDS = sorted(glob.glob(os.path.join(ROOT, "examples", "*", "index.html"))) + [
    os.path.join(ROOT, "skills", "dramatic-dashboard-design", "templates", "board.html")]

sys.path.insert(0, SCRIPTS)
import shoot  # noqa: E402

CHROME = shoot.find_chrome()


class ExampleAuditTests(unittest.TestCase):
    def test_every_example_passes_strict_audit(self):
        for board in BOARDS:
            with self.subTest(board=os.path.relpath(board, ROOT)):
                r = subprocess.run([sys.executable, AUDIT, board, "--strict"], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stdout)

    def test_every_example_is_self_contained_and_labelled_demo(self):
        for board in BOARDS:
            with self.subTest(board=os.path.relpath(board, ROOT)):
                with open(board, encoding="utf-8") as fh:
                    text = fh.read()
                self.assertIn("Demo data", text)
                self.assertNotRegex(text, r"<(?:script|link|img)\b[^>]*(?:src|href)\s*=\s*[\"']https?://")


@unittest.skipUnless(CHROME, "no Chrome/Chromium/Edge installed")
class ExampleLayoutTests(unittest.TestCase):
    def test_every_example_fits_and_has_parity(self):
        for board in BOARDS:
            with self.subTest(board=os.path.relpath(board, ROOT)), tempfile.TemporaryDirectory() as out:
                r = subprocess.run([sys.executable, SHOOT, board, "--check", "--sizes", "1512x800,1366x768,390x844", "--out", out],
                                   capture_output=True, text=True, timeout=300)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("fits one screen", r.stdout)

    def test_every_example_survives_wide_fallback_fonts(self):
        # a Linux TV box (or CI runner) without DIN/Bahnschrift renders the HUD font much wider
        for board in BOARDS:
            with self.subTest(board=os.path.relpath(board, ROOT)), tempfile.TemporaryDirectory() as out:
                r = subprocess.run([sys.executable, SHOOT, board, "--check", "--wide-fonts", "--sizes", "1366x768,390x844", "--out", out],
                                   capture_output=True, text=True, timeout=300)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
