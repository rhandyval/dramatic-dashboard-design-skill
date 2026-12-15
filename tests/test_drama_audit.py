"""Tests for skills/dramatic-dashboard-design/scripts/drama_audit.py (stdlib unittest)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPT = os.path.join(ROOT, "skills", "dramatic-dashboard-design", "scripts", "drama_audit.py")
TEMPLATE = os.path.join(ROOT, "skills", "dramatic-dashboard-design", "templates", "board.html")

sys.path.insert(0, os.path.dirname(SCRIPT))
import drama_audit  # noqa: E402


def codes(findings):
    return sorted({f.code for f in findings})


def page(css="", js="", body="<main></main>", head_extra=""):
    return (
        "<!DOCTYPE html><html><head>"
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        + head_extra
        + "<style>" + css + "</style></head><body>" + body
        + "<script>" + js + "</script></body></html>"
    )


CALM_CSS = """
body { margin: 0; }
.board { height: 100dvh; overflow: hidden; }
.tile { cursor: pointer; font-variant-numeric: tabular-nums; }
.tile:focus-visible { outline: 2px solid #22d3ee; }
.ring { animation: spin 60s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
"""
CALM_JS = "document.addEventListener('visibilitychange', function(){ if (document.hidden) {} }); setInterval(function(){}, 30000);"


class NeonTests(unittest.TestCase):
    def test_text_shadow_glow_is_an_error(self):
        f = drama_audit.audit_html(page(CALM_CSS + ".big { text-shadow: 0 0 22px #22d3ee; }", CALM_JS))
        self.assertIn("NEON_TEXT", codes(f))
        self.assertTrue(any(x.code == "NEON_TEXT" and x.severity == "error" for x in f))

    def test_text_shadow_none_or_zero_blur_is_fine(self):
        f = drama_audit.audit_html(page(CALM_CSS + ".a { text-shadow: none; } .b { text-shadow: 0 1px 0 rgba(0,0,0,.4); }", CALM_JS))
        self.assertNotIn("NEON_TEXT", codes(f))

    def test_drop_shadow_and_blur_filters_flagged(self):
        f = drama_audit.audit_html(page(CALM_CSS + ".bar { filter: drop-shadow(0 0 6px #2fe6a6); } .halo { filter: blur(12px); }", CALM_JS))
        self.assertIn("NEON_FILTER", codes(f))

    def test_coloured_box_shadow_glow_flagged_but_black_depth_shadow_ok(self):
        glow = drama_audit.audit_html(page(CALM_CSS + ".k { box-shadow: 0 0 20px rgba(47, 230, 166, .65); }", CALM_JS))
        self.assertIn("NEON_BOX", codes(glow))
        depth = drama_audit.audit_html(page(CALM_CSS + ".k { box-shadow: 0 24px 60px -30px rgba(0, 0, 0, .9), inset 0 1px 0 rgba(255,255,255,.03); }", CALM_JS))
        self.assertNotIn("NEON_BOX", codes(depth))

    def test_spread_only_ring_is_not_a_glow(self):
        f = drama_audit.audit_html(page(CALM_CSS + ".n { box-shadow: 0 0 0 4px rgba(255, 77, 94, .12); }", CALM_JS))
        self.assertNotIn("NEON_BOX", codes(f))

    def test_glow_inside_keyframes_is_caught(self):
        f = drama_audit.audit_html(page(CALM_CSS + "@keyframes hot { 50% { box-shadow: 0 0 22px 0 rgba(47, 230, 166, .65); } }", CALM_JS))
        self.assertIn("NEON_BOX", codes(f))


class MotionTests(unittest.TestCase):
    def test_animation_without_reduced_motion_is_an_error(self):
        css = ".ring { animation: spin 60s linear infinite; } @keyframes spin { to { transform: rotate(360deg); } }"
        f = drama_audit.audit_html(page(css, CALM_JS))
        self.assertIn("NO_REDUCED_MOTION", codes(f))

    def test_reduced_motion_in_js_counts(self):
        css = ".ring { animation: spin 60s linear infinite; } @keyframes spin { to { transform: rotate(360deg); } }"
        js = CALM_JS + " var R = matchMedia('(prefers-reduced-motion: reduce)');"
        f = drama_audit.audit_html(page(css, js))
        self.assertNotIn("NO_REDUCED_MOTION", codes(f))

    def test_frantic_infinite_loop_flagged(self):
        f = drama_audit.audit_html(page(CALM_CSS + ".x { animation: pulse .6s ease-in-out infinite; }", CALM_JS))
        self.assertIn("FRANTIC_LOOP", codes(f))

    def test_slow_loop_and_one_shot_fast_animation_are_fine(self):
        f = drama_audit.audit_html(page(CALM_CSS + ".x { animation: rise .5s ease-out both; } .y { animation: ping 1.6s ease-out infinite; }", CALM_JS))
        self.assertNotIn("FRANTIC_LOOP", codes(f))

    def test_too_many_loops_warns(self):
        loops = "".join(".l%d { animation: a%d %ds linear infinite; }" % (i, i, 8 + i) for i in range(16))
        f = drama_audit.audit_html(page(CALM_CSS + loops, CALM_JS))
        self.assertIn("LOOP_BUDGET", codes(f))

    def test_timers_without_visibility_pause_warn(self):
        f = drama_audit.audit_html(page(CALM_CSS, "setInterval(function(){}, 1000); requestAnimationFrame(function(){});"))
        self.assertIn("NO_VISIBILITY_PAUSE", codes(f))


class LayoutAndChoiceTests(unittest.TestCase):
    def test_no_one_screen_mode_is_info(self):
        css = CALM_CSS.replace(".board { height: 100dvh; overflow: hidden; }", "")
        f = drama_audit.audit_html(page(css, CALM_JS))
        self.assertIn("NO_ONE_SCREEN", codes(f))

    def test_one_screen_split_across_body_and_app_is_recognised(self):
        css = CALM_CSS.replace(".board { height: 100dvh; overflow: hidden; }", "body { margin: 0; overflow: hidden; } .app { height: 100vh; height: 100dvh; display: grid; }")
        f = drama_audit.audit_html(page(css, CALM_JS))
        self.assertNotIn("NO_ONE_SCREEN", codes(f))

    def test_tall_but_scrolling_page_is_not_one_screen(self):
        css = CALM_CSS.replace(".board { height: 100dvh; overflow: hidden; }", ".hero { min-height: 100vh; }")
        f = drama_audit.audit_html(page(css, CALM_JS))
        self.assertIn("NO_ONE_SCREEN", codes(f))

    def test_radar_markup_warns(self):
        f = drama_audit.audit_html(page(CALM_CSS, CALM_JS, body='<svg class="threat-radar"></svg>'))
        self.assertIn("RADAR", codes(f))

    def test_polar_maths_and_prose_are_not_radar(self):
        js = CALM_JS + " function polarToCartesian(cx, cy, r, a) { return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; }"
        f = drama_audit.audit_html(page(CALM_CSS, js, body="<p>A polar night palette.</p>"))
        self.assertNotIn("RADAR", codes(f))

    def test_polar_area_chart_config_warns(self):
        f = drama_audit.audit_html(page(CALM_CSS, CALM_JS + " new Chart(ctx, { type: 'polarArea', data: d });"))
        self.assertIn("RADAR", codes(f))

    def test_clickable_without_focus_visible_warns(self):
        css = CALM_CSS.replace(".tile:focus-visible { outline: 2px solid #22d3ee; }", "")
        f = drama_audit.audit_html(page(css, CALM_JS))
        self.assertIn("NO_FOCUS_VISIBLE", codes(f))

    def test_missing_viewport_meta_warns(self):
        html = page(CALM_CSS, CALM_JS).replace('<meta name="viewport" content="width=device-width, initial-scale=1">', "")
        f = drama_audit.audit_html(html)
        self.assertIn("NO_VIEWPORT", codes(f))

    def test_red_overuse_warns(self):
        reds = "".join(".r%d { color: #ff2a2a; }" % i for i in range(14))
        f = drama_audit.audit_html(page(CALM_CSS + reds, CALM_JS))
        self.assertIn("RED_OVERUSE", codes(f))

    def test_external_requests_flagged(self):
        f = drama_audit.audit_html(page(CALM_CSS, CALM_JS, head_extra='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Orbitron">'))
        self.assertIn("EXTERNAL_REQUEST", codes(f))


class CalmPageTests(unittest.TestCase):
    def test_calm_page_has_no_errors_or_warnings(self):
        f = drama_audit.audit_html(page(CALM_CSS, CALM_JS))
        self.assertEqual([x for x in f if x.severity in ("error", "warn")], [], f)


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, SCRIPT] + list(args), capture_output=True, text=True)

    def test_exit_code_1_on_errors_and_json_output(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "bad.html")
            with open(p, "w") as fh:
                fh.write(page(".big { text-shadow: 0 0 22px #22d3ee; }", ""))
            r = self.run_cli(p, "--json")
            self.assertEqual(r.returncode, 1, r.stderr)
            data = json.loads(r.stdout)
            self.assertTrue(any(x["code"] == "NEON_TEXT" for x in data["findings"]))

    def test_css_file_input(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "board.css")
            with open(p, "w") as fh:
                fh.write(".a { filter: drop-shadow(0 0 4px #0ff); }")
            r = self.run_cli(p, "--json")
            data = json.loads(r.stdout)
            self.assertTrue(any(x["code"] == "NEON_FILTER" for x in data["findings"]))

    def test_template_passes_clean(self):
        r = self.run_cli(TEMPLATE, "--json")
        data = json.loads(r.stdout)
        bad = [x for x in data["findings"] if x["severity"] in ("error", "warn")]
        self.assertEqual(bad, [], json.dumps(bad, indent=1))
        self.assertEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
