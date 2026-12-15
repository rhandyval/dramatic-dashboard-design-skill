"""Integration tests for scripts/shoot.py. Skipped when no Chrome/Chromium/Edge is installed."""
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPTS = os.path.join(ROOT, "skills", "dramatic-dashboard-design", "scripts")
SHOOT = os.path.join(SCRIPTS, "shoot.py")
TEMPLATE = os.path.join(ROOT, "skills", "dramatic-dashboard-design", "templates", "board.html")

sys.path.insert(0, SCRIPTS)
import shoot  # noqa: E402

CHROME = shoot.find_chrome()


@unittest.skipUnless(CHROME, "no Chrome/Chromium/Edge installed")
class ShootTests(unittest.TestCase):
    def run_shoot(self, *args):
        return subprocess.run([sys.executable, SHOOT] + list(args), capture_output=True, text=True, timeout=240)

    def test_template_passes_check_at_laptop_and_phone(self):
        with tempfile.TemporaryDirectory() as out:
            r = self.run_shoot(TEMPLATE, "--check", "--sizes", "1512x800,390x844", "--out", out)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("fits one screen", r.stdout)
            self.assertIn("numbers equal their detail totals", r.stdout)
            self.assertEqual(len([f for f in os.listdir(out) if f.endswith(".png")]), 2)

    def test_viewport_is_exact_below_headless_minimum(self):
        with tempfile.TemporaryDirectory() as d:
            page = os.path.join(d, "probe.html")
            with open(page, "w") as fh:
                fh.write('<!DOCTYPE html><meta name="viewport" content="width=device-width, initial-scale=1"><body><p>hi</p></body>')
            r = self.run_shoot(page, "--check", "--sizes", "390x844", "--out", d, "--cards", "p")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertNotIn("viewport came out", r.stdout)

    def test_check_catches_positioned_content_spilling_out_of_its_box(self):
        with tempfile.TemporaryDirectory() as d:
            page = os.path.join(d, "spill.html")
            with open(page, "w") as fh:
                fh.write('<!DOCTYPE html><meta name="viewport" content="width=device-width, initial-scale=1">'
                         '<style>.box{position:relative;height:100px;width:300px}.t{position:absolute;top:0;left:0;width:200px;height:160px;background:#123}</style>'
                         '<body><div class="box"><div class="t"></div></div><p>caption under the box</p></body>')
            r = self.run_shoot(page, "--check", "--sizes", "1512x800", "--out", d, "--cards", "p")
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("outside its box", r.stdout)

    def test_check_catches_text_cut_off_sideways(self):
        with tempfile.TemporaryDirectory() as d:
            page = os.path.join(d, "cut.html")
            with open(page, "w") as fh:
                fh.write('<!DOCTYPE html><meta name="viewport" content="width=device-width, initial-scale=1">'
                         '<style>.tile{width:40px;overflow:hidden;white-space:nowrap}.ok{width:40px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}</style>'
                         '<body><div class="ok">ellipsis is intended here</div><div style="width:40px;overflow:hidden;display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical">clamped words are intended</div><div class="tile"><b>$2,345.67</b></div></body>')
            r = self.run_shoot(page, "--check", "--sizes", "1512x800", "--out", d, "--cards", "p")
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("cut off sideways", r.stdout)
            self.assertIn("$2,345.67", r.stdout)
            self.assertNotIn("ellipsis is intended", r.stdout)

    def test_wide_fonts_exposes_a_number_that_only_fits_in_a_narrow_font(self):
        with tempfile.TemporaryDirectory() as d:
            page = os.path.join(d, "font.html")
            with open(page, "w") as fh:
                fh.write('<!DOCTYPE html><meta name="viewport" content="width=device-width, initial-scale=1">'
                         '<style>:root{--hud:"Arial Narrow","Liberation Sans Narrow",monospace}.t{width:110px;overflow:hidden;white-space:nowrap;font:700 30px/1 var(--hud)}</style>'
                         '<body><div class="t">$141.17</div></body>')
            r = self.run_shoot(page, "--check", "--wide-fonts", "--sizes", "1512x800", "--out", d, "--cards", "p")
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("cut off sideways", r.stdout)
            self.assertTrue(any(f.endswith("-wide.png") for f in os.listdir(d)))

    def test_soak_catches_numbers_going_stale(self):
        with tempfile.TemporaryDirectory() as d:
            page = os.path.join(d, "stale.html")
            with open(page, "w") as fh:
                fh.write('<!DOCTYPE html><meta name="viewport" content="width=device-width, initial-scale=1"><body><b id=n>3</b>'
                         '<script>var data=3; setTimeout(function(){data=4}, 2500);'
                         'window.Board={selfTest:function(){return Number(document.getElementById("n").textContent)===data?"ok: 1 numbers equal their detail totals":["n: card 3 vs detail "+data]}};</script></body>')
            r = self.run_shoot(page, "--check", "--soak", "6", "--wait", "500", "--sizes", "1512x800", "--out", d, "--cards", "p")
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("soak", r.stdout)

    def test_check_catches_overflow_overlap_and_js_errors(self):
        with tempfile.TemporaryDirectory() as d:
            page = os.path.join(d, "bad.html")
            with open(page, "w") as fh:
                fh.write('<!DOCTYPE html><meta name="viewport" content="width=device-width, initial-scale=1">'
                         '<style>body{margin:0} .wide{width:2400px;height:20px} section{height:100px;width:300px}'
                         ' .b{margin-top:-60px}</style><body><div class="wide"></div>'
                         '<section class="a"></section><section class="b"></section>'
                         '<p>[object HTMLElement]</p><script>null.x</script></body>')
            r = self.run_shoot(page, "--check", "--sizes", "1512x800", "--out", d)
            self.assertEqual(r.returncode, 1)
            self.assertTrue(re.search(r"horizontal overflow", r.stdout), r.stdout)
            self.assertIn("overlaps", r.stdout)
            self.assertIn("JS errors", r.stdout)
            self.assertIn("broken text", r.stdout)


if __name__ == "__main__":
    unittest.main()
