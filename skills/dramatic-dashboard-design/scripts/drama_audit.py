#!/usr/bin/env python3
"""drama_audit.py - static check of a dashboard against the dramatic-dashboard-design rules.

Reads .html, .css and .js files (or folders of them) and reports what breaks the
"dramatic, never tacky" contract: neon glows, frantic loops, no reduced-motion
path, timers that keep running in a hidden tab, radar charts, red everywhere,
clickable things without a keyboard focus style, and so on.

    python3 drama_audit.py board.html
    python3 drama_audit.py public/css public/js --json
    python3 drama_audit.py board.html --strict      # warnings fail too

Exit code: 0 = clean (or only warn/info), 1 = at least one error (or a warning
with --strict), 2 = bad usage. Standard library only, Python 3.8+.
"""
import argparse
import colorsys
import json
import os
import re
import sys

SEVERITY_ORDER = {"error": 0, "warn": 1, "info": 2}
LOOP_BUDGET = 12          # distinct infinite animations before the screen gets busy
FRANTIC_SECONDS = 1.0     # an infinite loop faster than this reads as nervous
GLOW_BLUR_PX = 6.0        # coloured shadow blur at or above this = a glow
TEXT_BLUR_PX = 2.0        # text-shadow blur above this = a glow
RED_BUDGET = 12           # red-ish colour literals before red stops meaning "act now"


class Finding:
    __slots__ = ("code", "severity", "message", "file", "line")

    def __init__(self, code, severity, message, file="", line=0):
        self.code, self.severity, self.message, self.file, self.line = code, severity, message, file, line

    def as_dict(self):
        return {"code": self.code, "severity": self.severity, "message": self.message, "file": self.file, "line": self.line}

    def __repr__(self):
        return "%s:%s %s %s" % (self.file, self.line, self.code, self.message)


# ── source extraction ─────────────────────────────────────────────────────

class Chunk:
    """A piece of CSS or JS with the line it starts on in its file."""
    __slots__ = ("kind", "text", "line", "file")

    def __init__(self, kind, text, line, file):
        self.kind, self.text, self.line, self.file = kind, text, line, file

    def line_at(self, pos):
        return self.line + self.text.count("\n", 0, pos)


def _blank(m):
    """Replace a comment with spaces but keep its newlines, so line numbers hold."""
    return re.sub(r"[^\n]", " ", m.group(0))


def strip_css_comments(text):
    return re.sub(r"/\*.*?\*/", _blank, text, flags=re.S)


def strip_js_comments(text):
    text = re.sub(r"/\*.*?\*/", _blank, text, flags=re.S)
    return re.sub(r"(?<![:\\'\"])//[^\n]*", _blank, text)


def chunks_from_html(html, file):
    out = []
    for m in re.finditer(r"<style\b[^>]*>(.*?)</style>", html, flags=re.S | re.I):
        out.append(Chunk("css", strip_css_comments(m.group(1)), html.count("\n", 0, m.start(1)) + 1, file))
    for m in re.finditer(r"<script\b([^>]*)>(.*?)</script>", html, flags=re.S | re.I):
        if re.search(r"\bsrc\s*=", m.group(1)):
            continue
        out.append(Chunk("js", strip_js_comments(m.group(2)), html.count("\n", 0, m.start(2)) + 1, file))
    for m in re.finditer(r"\bstyle\s*=\s*\"([^\"]*)\"", html):
        out.append(Chunk("css", "{" + m.group(1) + "}", html.count("\n", 0, m.start(1)) + 1, file))
    return out


# ── CSS helpers ───────────────────────────────────────────────────────────

def declarations(chunk):
    """Yield (prop, value, line) for every declaration in the innermost blocks."""
    for block in re.finditer(r"\{([^{}]*)\}", chunk.text):
        body, start = block.group(1), block.start(1)
        pos = 0
        for part in body.split(";"):
            m = re.match(r"\s*([-a-zA-Z]+)\s*:\s*(.+?)\s*$", part, flags=re.S)
            if m:
                yield m.group(1).lower(), m.group(2), chunk.line_at(start + pos + m.start(1))
            pos += len(part) + 1


def split_top(value, sep=","):
    """Split on sep outside parentheses."""
    parts, depth, cur = [], 0, []
    for ch in value:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == sep and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    parts.append("".join(cur))
    return [p.strip() for p in parts if p.strip()]


LENGTH = re.compile(r"^(-?\d*\.?\d+)(px|em|rem)?$")


def shadow_parts(shadow):
    """Return (lengths_in_px, colour_text, inset) for one shadow."""
    tokens = re.findall(r"[a-zA-Z-]+\([^()]*(?:\([^()]*\)[^()]*)*\)|\S+", shadow)
    lengths, colour, inset = [], [], False
    for t in tokens:
        if t == "inset":
            inset = True
            continue
        m = LENGTH.match(t)
        if m and (m.group(2) or float(m.group(1)) == 0 or len(lengths) < 4):
            n = float(m.group(1))
            if m.group(2) in ("em", "rem"):
                n *= 16
            lengths.append(n)
        else:
            colour.append(t)
    return lengths, " ".join(colour), inset


NAMED = {"black": (0, 0, 0), "white": (255, 255, 255), "red": (255, 0, 0), "cyan": (0, 255, 255),
         "aqua": (0, 255, 255), "lime": (0, 255, 0), "magenta": (255, 0, 255), "fuchsia": (255, 0, 255),
         "orange": (255, 165, 0), "yellow": (255, 255, 0), "blue": (0, 0, 255), "gray": (128, 128, 128),
         "grey": (128, 128, 128)}


def parse_colour(text):
    """Return (r, g, b) or None when it cannot be known (var(), currentColor...)."""
    t = text.strip().lower()
    m = re.search(r"#([0-9a-f]{3,8})\b", t)
    if m:
        h = m.group(1)
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h[:3])
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.search(r"rgba?\(\s*([\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)", t)
    if m:
        return tuple(float(x) for x in m.groups())
    m = re.search(r"hsla?\(\s*([\d.]+)(?:deg)?[\s,]+([\d.]+)%[\s,]+([\d.]+)%", t)
    if m:
        h, s, l = float(m.group(1)) / 360, float(m.group(2)) / 100, float(m.group(3)) / 100
        r, g, b = colorsys.hls_to_rgb(h, l, s)
        return (r * 255, g * 255, b * 255)
    for name, rgb in NAMED.items():
        if re.search(r"\b%s\b" % name, t):
            return rgb
    return None


def is_transparent(text):
    t = text.strip().lower()
    if t in ("transparent", "none") or not t:
        return True
    m = re.search(r"rgba\([^)]*[\s,/]\s*(0?\.?0+)\s*\)$", t)
    return bool(m)


def is_coloured(text):
    """True when a shadow colour is saturated (a glow) or unknowable (var/color-mix)."""
    if is_transparent(text):
        return False
    rgb = parse_colour(text)
    if rgb is None:
        return bool(re.search(r"var\(|color-mix|currentcolor", text, flags=re.I))
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb))
    return s > 0.25 and l > 0.15


def is_red(rgb):
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb))
    hue = h * 360
    return (hue >= 345 or hue <= 12) and s > 0.5 and 0.3 <= l <= 0.75


def seconds(token):
    m = re.match(r"^(\d*\.?\d+)(ms|s)$", token)
    if not m:
        return None
    n = float(m.group(1))
    return n / 1000 if m.group(2) == "ms" else n


# ── the audit ─────────────────────────────────────────────────────────────

def audit_chunks(chunks, html_files=()):
    findings = []
    css = [c for c in chunks if c.kind == "css"]
    js = [c for c in chunks if c.kind == "js"]
    all_css = "\n".join(c.text for c in css)
    all_js = "\n".join(c.text for c in js)

    def add(code, severity, message, chunk=None, line=0):
        findings.append(Finding(code, severity, message, chunk.file if chunk else "", line))

    has_animation = bool(re.search(r"@keyframes", all_css)) or bool(re.search(r"\banimation(-name)?\s*:", all_css))
    has_animation = has_animation or bool(re.search(r"\.animate\(", all_js))
    loops = {}
    red_hits = 0

    for c in css:
        for prop, value, line in declarations(c):
            v = value.lower()
            if prop == "text-shadow" and v.strip() != "none":
                for sh in split_top(value):
                    lengths, colour, _ = shadow_parts(sh)
                    blur = lengths[2] if len(lengths) > 2 else 0
                    if blur > TEXT_BLUR_PX and not is_transparent(colour):
                        add("NEON_TEXT", "error", "text-shadow glow (%s). Numbers and titles stay crisp: drop the glow, use colour or weight." % sh.strip(), c, line)
                        break
            elif prop in ("filter", "-webkit-filter") and re.search(r"drop-shadow\(|blur\(", v):
                add("NEON_FILTER", "error", "filter %s makes a halo. Use a flat accent or a 1px frame instead." % value.strip(), c, line)
            elif prop == "box-shadow" and v.strip() != "none":
                for sh in split_top(value):
                    lengths, colour, _ = shadow_parts(sh)
                    blur = lengths[2] if len(lengths) > 2 else 0
                    if blur >= GLOW_BLUR_PX and is_coloured(colour):
                        add("NEON_BOX", "error", "coloured box-shadow glow (%s). Keep shadows black for depth; mark state with a border, fill or accent bar." % sh.strip(), c, line)
                        break
            elif prop in ("animation", "animation-duration"):
                for anim in split_top(value):
                    toks = anim.split()
                    if prop == "animation" and "infinite" not in toks:
                        continue
                    if prop == "animation":
                        name = next((t for t in toks if re.match(r"^[a-zA-Z_][\w-]*$", t) and t not in (
                            "infinite", "linear", "ease", "ease-in", "ease-out", "ease-in-out", "both", "forwards",
                            "backwards", "none", "alternate", "alternate-reverse", "reverse", "normal", "paused",
                            "running", "step-start", "step-end")), "?")
                        loops.setdefault(name, line)
                    dur = next((seconds(t) for t in toks if seconds(t) is not None), None)
                    if prop == "animation" and dur is not None and dur < FRANTIC_SECONDS:
                        add("FRANTIC_LOOP", "warn", "infinite animation every %.2fs (%s). Ambient loops run slow (6 s+); live pings 1.2-2 s." % (dur, anim.strip()), c, line)
            for m in re.finditer(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)", value):
                rgb = parse_colour(m.group(0))
                if rgb and is_red(rgb):
                    red_hits += 1

    if has_animation and "prefers-reduced-motion" not in all_css and "prefers-reduced-motion" not in all_js:
        add("NO_REDUCED_MOTION", "error", "animations without a prefers-reduced-motion path. Add @media (prefers-reduced-motion: reduce) that stops every loop and shows final values.")

    if len(loops) > LOOP_BUDGET:
        add("LOOP_BUDGET", "warn", "%d different infinite animations (%s). Past %d the screen feels busy: keep the hero, the live dot, one scan, the spotlight." % (
            len(loops), ", ".join(sorted(loops)), LOOP_BUDGET))

    if re.search(r"\bsetInterval\s*\(|\brequestAnimationFrame\s*\(|\bsetTimeout\s*\(", all_js) and not re.search(r"visibilitychange|document\.hidden|visibilityState", all_js):
        add("NO_VISIBILITY_PAUSE", "warn", "timers or animation frames with no visibilitychange handling. Pause polling and the spotlight while the tab is hidden; refresh on return.")

    # one-screen = something is exactly viewport-tall AND the page cannot scroll
    # (either that block clips, or html/body clips)
    full_height = clipped = False
    for c in css:
        for block in re.finditer(r"([^{};]*)\{([^{}]*)\}", c.text):
            sel, b = block.group(1).lower(), block.group(2).lower()
            tall = re.search(r"(?:^|[;\s])(?:height|max-height)\s*:[^;]*100[dsl]?vh", b)
            clips = re.search(r"overflow(?:-y)?\s*:\s*(?:hidden|clip)", b)
            if tall:
                full_height = True
            if tall and clips:
                clipped = True
            if clips and re.search(r"(?:^|[\s,>])(?:html|body)(?:$|[\s,:.\[])", sel.strip() + " "):
                clipped = True
    one_screen = full_height and clipped
    if css and not one_screen:
        add("NO_ONE_SCREEN", "info", "no one-screen mode found (a 100dvh-tall container with overflow hidden). A wallboard should fit one landscape screen without scrolling.")

    if red_hits > RED_BUDGET:
        add("RED_OVERUSE", "warn", "%d red colour literals. Red means 'act now': keep it for the critical state, define it once as a token." % red_hits)

    if re.search(r"cursor\s*:\s*pointer", all_css) or re.search(r"addEventListener\(\s*['\"]click|onclick", all_js):
        if not re.search(r":focus-visible|:focus\b", all_css):
            add("NO_FOCUS_VISIBLE", "warn", "clickable cards without a :focus-visible style. Every clickable card needs a visible keyboard focus ring.")

    if re.search(r"tabular-nums", all_css) is None and css:
        add("NO_TABULAR_NUMS", "info", "no font-variant-numeric: tabular-nums. Counting numbers jitter without it.")

    for f, html in html_files:
        scan = re.sub(r"<!--.*?-->", "", html, flags=re.S)
        if not re.search(r"<meta[^>]+name=[\"']viewport", scan, flags=re.I):
            findings.append(Finding("NO_VIEWPORT", "warn", "no <meta name=viewport>. Phones will render the desktop layout zoomed out.", f, 0))
        for m in re.finditer(r"<(?:link|script|img|iframe)\b[^>]*(?:href|src)\s*=\s*[\"'](https?:)?//", scan, flags=re.I):
            findings.append(Finding("EXTERNAL_REQUEST", "warn", "external resource %s. Wallboards often run offline or behind a strict CSP: self-host fonts and libraries." % m.group(0)[:80], f, html.count("\n", 0, m.start()) + 1))
    for c in css:
        for m in re.finditer(r"(?:@import\s+|url\()\s*[\"']?(https?:)?//", c.text):
            add("EXTERNAL_REQUEST", "warn", "external CSS resource. Self-host it.", c, c.line_at(m.start()))

    # radar / polar-area / spider charts, by identifier: class and id attributes, CSS, JS.
    # Prose ("polar night") and ring maths (polarToCartesian) do not count.
    attrs = " ".join(" ".join(re.findall(r"\b(?:class|id)\s*=\s*[\"']([^\"']*)", h)) for _, h in html_files)
    chart_words = re.compile(r"radar|polar[-_]?area|spider[-_]?(?:chart|web)|\btype\s*:\s*['\"]polar", re.I)
    m = chart_words.search(" ".join([all_css, all_js, attrs]))
    if m:
        add("RADAR", "warn", "radar/polar chart found. Radars are hard to read and tire viewers: use bars, a treemap, lanes or lines unless the user asked for one.")

    findings.sort(key=lambda x: (SEVERITY_ORDER[x.severity], x.file, x.line, x.code))
    return findings


def audit_html(html, file="<html>"):
    return audit_chunks(chunks_from_html(html, file), [(file, html)])


def collect(paths):
    chunks, html_files = [], []
    files = []
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, names in os.walk(p):
                dirs[:] = [d for d in dirs if d not in ("node_modules", ".git", "dist", "build", "vendor")]
                for n in sorted(names):
                    if n.endswith((".html", ".htm", ".css", ".js", ".mjs")) and not n.endswith(".min.js"):
                        files.append(os.path.join(root, n))
        else:
            files.append(p)
    for f in files:
        with open(f, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        if f.endswith((".html", ".htm")):
            chunks += chunks_from_html(text, f)
            html_files.append((f, text))
        elif f.endswith(".css"):
            chunks.append(Chunk("css", strip_css_comments(text), 1, f))
        else:
            chunks.append(Chunk("js", strip_js_comments(text), 1, f))
    return chunks, html_files, files


def main(argv=None):
    ap = argparse.ArgumentParser(description="Audit a dashboard against the dramatic-dashboard-design rules.")
    ap.add_argument("paths", nargs="+", help=".html/.css/.js files or folders")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--strict", action="store_true", help="warnings also fail (exit 1)")
    args = ap.parse_args(argv)
    for p in args.paths:
        if not os.path.exists(p):
            print("no such file: %s" % p, file=sys.stderr)
            return 2
    chunks, html_files, files = collect(args.paths)
    findings = audit_chunks(chunks, html_files)
    counts = {s: sum(1 for f in findings if f.severity == s) for s in SEVERITY_ORDER}
    failed = counts["error"] > 0 or (args.strict and counts["warn"] > 0)
    if args.json:
        print(json.dumps({"files": files, "counts": counts, "findings": [f.as_dict() for f in findings]}, indent=1))
    else:
        if not findings:
            print("drama_audit: clean (%d file%s)" % (len(files), "" if len(files) == 1 else "s"))
        for f in findings:
            where = "%s:%s" % (os.path.relpath(f.file) if f.file and os.path.exists(f.file) else f.file, f.line) if f.file else "(page)"
            print("%-5s %-19s %s  %s" % (f.severity.upper(), f.code, where, f.message))
        if findings:
            print("\n%d error, %d warn, %d info" % (counts["error"], counts["warn"], counts["info"]))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
