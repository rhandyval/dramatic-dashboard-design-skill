#!/usr/bin/env python3
"""shoot.py - screenshot a dashboard at the sizes that matter, and check its layout.

Drives the Chrome / Chromium / Edge already on the machine over the DevTools
protocol, so every viewport is exact (plain headless --window-size cannot go
below 500 px and loses height to window chrome). Standard library only, Python 3.8+.

    python3 shoot.py board.html                    # PNGs at laptop, small laptop, wallboard, phone
    python3 shoot.py http://localhost:3000/ops     # a running app works too
    python3 shoot.py board.html --check            # + overflow / overlap / spill / JS errors / selfTest
    python3 shoot.py board.html --check --soak 60  # + re-run Board.selfTest() every 2 s for 60 s
    python3 shoot.py board.html --check --wide-fonts  # as a Linux TV box without your fonts shows it
    python3 shoot.py board.html --still            # with prefers-reduced-motion: reduce
    python3 shoot.py board.html --sizes 1512x800,1920x1080 --scale 2 --out shots/
    python3 shoot.py "board.html#open=p1"          # a deep link (opens a detail window)

Default sizes:
    1512x800   14" laptop at 100 % zoom (the size people actually review on)
    1366x768   small laptop
    1920x1080  wallboard / TV
    390x844    phone

--check reports, per size: horizontal overflow; vertical overflow on one-screen
sizes (landscape >= 1100x600); overlapping sibling cards; uncaught JS errors;
and window.Board.selfTest() when the page defines it (card numbers vs. detail
totals). Exit code 1 when a check fails or a shot cannot be taken.
"""
import argparse
import base64
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request

DEFAULT_SIZES = "1512x800,1366x768,1920x1080,390x844"
CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]
NAMES = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "microsoft-edge", "msedge"]

# --wide-fonts: replace the --hud and --ui font tokens with a wide fallback, the way a
# Linux kiosk or TV stick without DIN/Bahnschrift/Roboto Condensed renders the board.
WIDE_FONTS = r"""(function () {
  var css = ':root:root{--hud:Verdana,"DejaVu Sans",sans-serif!important;--ui:Verdana,"DejaVu Sans",sans-serif!important}';
  function add() { if (!document.documentElement) return false; var st = document.createElement('style'); st.textContent = css; document.documentElement.appendChild(st); return true; }
  if (!add()) new MutationObserver(function (m, o) { if (add()) o.disconnect(); }).observe(document, { childList: true });
})();"""

PROBE = r"""(function (sel) {
  var d = document.documentElement, W = innerWidth, H = innerHeight, out = { w: W, h: H };
  out.overflowX = d.scrollWidth > W + 1 ? d.scrollWidth - W : 0;
  out.oneScreen = W >= 1100 && H >= 600 && W > H;
  out.overflowY = out.oneScreen && d.scrollHeight > H + 1 ? d.scrollHeight - H : 0;
  function name(e) { return e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : ''); }
  var els = Array.prototype.slice.call(document.querySelectorAll(sel)).filter(function (e) {
    var r = e.getBoundingClientRect(), cs = getComputedStyle(e);
    return r.width > 4 && r.height > 4 && cs.position !== 'absolute' && cs.position !== 'fixed' && cs.visibility !== 'hidden';
  });
  var overlaps = [];
  els.forEach(function (a, i) { els.slice(i + 1).forEach(function (b) {
    if (a.parentElement !== b.parentElement || a.contains(b) || b.contains(a)) return;
    var r = a.getBoundingClientRect(), s = b.getBoundingClientRect();
    var ix = Math.min(r.right, s.right) - Math.max(r.left, s.left), iy = Math.min(r.bottom, s.bottom) - Math.max(r.top, s.top);
    if (ix > 2 && iy > 2) overlaps.push(name(a) + ' x ' + name(b) + ' (' + Math.round(ix) + 'x' + Math.round(iy) + 'px)');
  }); });
  out.overlaps = overlaps.slice(0, 20);
  var spills = [];
  Array.prototype.forEach.call(document.querySelectorAll('body *'), function (e) {
    var cs = getComputedStyle(e);
    if (cs.position !== 'absolute' || cs.visibility === 'hidden' || cs.display === 'none') return;
    var p = e.offsetParent;
    if (!p || p === document.body || p === document.documentElement) return;
    var r = e.getBoundingClientRect(), q = p.getBoundingClientRect();
    if (r.width < 8 || r.height < 8 || q.width < 8 || q.height < 8) return;
    if (r.right > q.right + 2 || r.bottom > q.bottom + 2 || r.left < q.left - 2 || r.top < q.top - 2) spills.push(name(e) + ' spills out of ' + name(p));
  });
  out.spills = spills.slice(0, 20);
  // text cut off sideways by a box with overflow hidden/clip (and no ellipsis): "$2…" in a thin tile
  var cut = [], walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), rg = document.createRange(), tn;
  while ((tn = walker.nextNode()) && cut.length < 20) {
    var te = tn.parentElement;
    if (!tn.textContent.trim() || !te || te instanceof SVGElement || te.closest('script,style,[hidden]')) continue;
    if (getComputedStyle(te).visibility === 'hidden') continue;
    rg.selectNodeContents(tn);
    var tr = rg.getBoundingClientRect();
    if (tr.width < 1 || tr.height < 1) continue;
    for (var a = te; a && a !== document.body; a = a.parentElement) {
      var as = getComputedStyle(a);
      if (as.textOverflow === 'ellipsis' || (as.webkitLineClamp && as.webkitLineClamp !== 'none') || as.overflowX === 'auto' || as.overflowX === 'scroll') break;
      if (as.overflowX !== 'hidden' && as.overflowX !== 'clip') continue;
      var ab = a.getBoundingClientRect(), faded = false;
      for (var o = te; o; o = o.parentElement) if (getComputedStyle(o).opacity === '0') { faded = true; break; }
      if (!faded && ab.width > 0 && (tr.right > ab.right + 2 || tr.left < ab.left - 2)) cut.push('"' + tn.textContent.trim().slice(0, 24) + '" in ' + name(te) + ' cut by ' + name(a));
      break;
    }
  }
  out.cut = cut;
  var txt = document.body ? document.body.innerText : '';
  out.junk = (txt.match(/\[object \w+\]|\bNaN\b|\bundefined\b/g) || []).slice(0, 5);
  try { if (window.Board && Board.selfTest) out.selfTest = Board.selfTest(); } catch (e) { out.selfTest = ['selfTest threw: ' + e]; }
  return out;
})(%s)"""


# ── a minimal DevTools client (websocket over a plain socket) ─────────────

class CDP:
    def __init__(self, ws_url, timeout=30):
        u = urllib.parse.urlparse(ws_url)
        self.sock = socket.create_connection((u.hostname, u.port), timeout=timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        req = ("GET %s HTTP/1.1\r\nHost: %s:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
               "Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n") % (u.path, u.hostname, u.port, key)
        self.sock.sendall(req.encode())
        head = b""
        while b"\r\n\r\n" not in head:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("DevTools handshake failed")
            head += chunk
        if b" 101 " not in head.split(b"\r\n", 1)[0]:
            raise ConnectionError("DevTools refused the websocket: %r" % head[:80])
        self.buf = head.split(b"\r\n\r\n", 1)[1]
        self.next_id = 0
        self.events = []

    def _read(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(1 << 16)
            if not chunk:
                raise ConnectionError("DevTools connection closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def _send(self, text):
        data = text.encode()
        head = bytearray([0x81])
        n = len(data)
        if n < 126:
            head.append(0x80 | n)
        elif n < 65536:
            head.append(0x80 | 126)
            head += struct.pack(">H", n)
        else:
            head.append(0x80 | 127)
            head += struct.pack(">Q", n)
        mask = os.urandom(4)
        head += mask
        self.sock.sendall(bytes(head) + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def _recv(self):
        parts = []
        while True:
            b1, b2 = self._read(2)
            op, n = b1 & 0x0F, b2 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._read(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._read(8))[0]
            mask = self._read(4) if b2 & 0x80 else None
            payload = self._read(n)
            if mask:
                payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
            if op == 0x8:
                raise ConnectionError("DevTools closed the connection")
            if op in (0x9, 0xA):
                continue
            parts.append(payload)
            if b1 & 0x80:
                return json.loads(b"".join(parts).decode("utf-8", "replace"))

    def call(self, method, params=None):
        self.next_id += 1
        mid = self.next_id
        self._send(json.dumps({"id": mid, "method": method, "params": params or {}}))
        while True:
            msg = self._recv()
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError("%s: %s" % (method, msg["error"].get("message")))
                return msg.get("result", {})
            if "method" in msg:
                self.events.append(msg)

    def wait_event(self, name, timeout):
        end = time.time() + timeout
        for i, e in enumerate(self.events):
            if e.get("method") == name:
                del self.events[i]
                return e
        self.sock.settimeout(1)
        try:
            while time.time() < end:
                try:
                    msg = self._recv()
                except socket.timeout:
                    continue
                if msg.get("method") == name:
                    return msg
                if "method" in msg:
                    self.events.append(msg)
        finally:
            self.sock.settimeout(30)
        return None

    def drain(self, seconds):
        """Keep reading events for `seconds` of real time (animations run meanwhile)."""
        end = time.time() + seconds
        self.sock.settimeout(0.25)
        try:
            while time.time() < end:
                try:
                    msg = self._recv()
                    if "method" in msg:
                        self.events.append(msg)
                except socket.timeout:
                    pass
        finally:
            self.sock.settimeout(30)

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


# ── browser ───────────────────────────────────────────────────────────────

def find_chrome(explicit=None):
    for c in [explicit, os.environ.get("CHROME")]:
        if c and os.path.exists(c):
            return c
    for c in CANDIDATES:
        if os.path.exists(c):
            return c
    for n in NAMES:
        p = shutil.which(n)
        if p:
            return p
    return None


def start_browser(chrome, profile):
    proc = subprocess.Popen([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                             "--no-default-browser-check", "--disable-extensions", "--mute-audio",
                             "--remote-debugging-port=0", "--remote-allow-origins=*", "--user-data-dir=" + profile,
                             "--window-size=1920,1080", "about:blank"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    end = time.time() + 30
    port = None
    port_file = os.path.join(profile, "DevToolsActivePort")
    while time.time() < end and port is None:
        if os.path.exists(port_file):
            with open(port_file) as fh:
                first = fh.readline().strip()
            if first.isdigit():
                port = int(first)
                break
        if proc.poll() is not None:
            raise RuntimeError("browser exited: " + (proc.stderr.read() or "")[-300:])
        time.sleep(0.1)
    if port is None:
        proc.kill()
        raise RuntimeError("browser did not open a DevTools port")
    return proc, port


def page_ws(port):
    for _ in range(50):
        try:
            with urllib.request.urlopen("http://127.0.0.1:%d/json/list" % port, timeout=5) as r:
                for t in json.loads(r.read().decode()):
                    if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                        return t["webSocketDebuggerUrl"]
        except OSError:
            pass
        time.sleep(0.1)
    raise RuntimeError("no page target")


def target_url(target):
    if re.match(r"^[a-z]+://", target):
        return target
    path, _, frag = target.partition("#")
    return "file://" + urllib.parse.quote(os.path.abspath(path)) + ("#" + frag if frag else "")


def parse_sizes(text):
    sizes = []
    for part in text.split(","):
        m = re.match(r"^\s*(\d+)x(\d+)\s*$", part)
        if not m:
            raise SystemExit("bad size: %r (use WIDTHxHEIGHT)" % part)
        sizes.append((int(m.group(1)), int(m.group(2))))
    return sizes


def report(res, errors):
    problems = []
    if res.get("overflowX"):
        problems.append("horizontal overflow %dpx" % res["overflowX"])
    if res.get("overflowY"):
        problems.append("scrolls %dpx on a one-screen size" % res["overflowY"])
    if res.get("overlaps"):
        problems.append("overlaps: " + "; ".join(res["overlaps"][:5]))
    if res.get("spills"):
        problems.append("positioned content outside its box (laid out before its box was final?): " + "; ".join(res["spills"][:4]))
    if res.get("cut"):
        problems.append("text cut off sideways (no ellipsis): " + "; ".join(res["cut"][:4]))
    if res.get("junk"):
        problems.append("broken text on screen: " + ", ".join(res["junk"]))
    if errors:
        problems.append("JS errors: " + "; ".join(errors[:3]))
    st = res.get("selfTest")
    if isinstance(st, list) and st:
        problems.append("selfTest: " + "; ".join(str(x) for x in st))
    return problems, st


def main(argv=None):
    ap = argparse.ArgumentParser(description="Screenshot and check a dashboard at real screen sizes.")
    ap.add_argument("target", help="local .html file (optionally with #hash) or http(s) URL")
    ap.add_argument("--sizes", default=DEFAULT_SIZES, help="comma list of WIDTHxHEIGHT (default %(default)s)")
    ap.add_argument("--out", default="shots", help="output folder (default ./shots)")
    ap.add_argument("--name", help="file name prefix (default: from the target)")
    ap.add_argument("--scale", type=float, default=1, help="device scale factor, 2 for retina-sharp images")
    ap.add_argument("--wait", type=int, default=3500, help="ms to wait after load, so entrance animations finish")
    ap.add_argument("--still", action="store_true", help="emulate prefers-reduced-motion: reduce")
    ap.add_argument("--wide-fonts", action="store_true", help="swap the --hud/--ui font tokens for a wide fallback (Verdana), as a Linux TV box without your fonts would show it")
    ap.add_argument("--check", action="store_true", help="also report overflow, overlaps, JS errors, selfTest")
    ap.add_argument("--soak", type=int, default=0, help="with --check: keep the page open N seconds, re-running Board.selfTest() every 2 s (catches numbers going stale between polls)")
    ap.add_argument("--full", action="store_true", help="capture the full page height, not just the viewport")
    ap.add_argument("--cards", default="section, article, .card, .panel, .tile, [role=button]", help="selector for the overlap check")
    ap.add_argument("--chrome", help="path to a Chrome/Chromium/Edge binary")
    args = ap.parse_args(argv)

    chrome = find_chrome(args.chrome)
    if not chrome:
        print("No Chrome/Chromium/Edge found. Install one or pass --chrome /path/to/binary (or set CHROME).", file=sys.stderr)
        return 2
    local = not re.match(r"^[a-z]+://", args.target)
    if local and not os.path.exists(args.target.partition("#")[0]):
        print("no such file: %s" % args.target, file=sys.stderr)
        return 2

    os.makedirs(args.out, exist_ok=True)
    base = args.name or re.sub(r"[^\w.-]+", "-", os.path.splitext(os.path.basename(args.target.partition("#")[0].rstrip("/")))[0] or "page")
    url = target_url(args.target)
    failed = False
    profile = tempfile.mkdtemp(prefix="drama-shoot-")
    proc = cdp = None
    try:
        proc, port = start_browser(chrome, profile)
        cdp = CDP(page_ws(port))
        cdp.call("Page.enable")
        if args.wide_fonts:
            cdp.call("Page.addScriptToEvaluateOnNewDocument", {"source": WIDE_FONTS})
        cdp.call("Runtime.enable")
        cdp.call("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "reduce" if args.still else "no-preference"}]})
        for w, h in parse_sizes(args.sizes):
            cdp.call("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": args.scale, "mobile": w < 700})
            cdp.call("Page.navigate", {"url": "about:blank"})
            cdp.wait_event("Page.loadEventFired", 10)
            cdp.events = []
            cdp.call("Page.navigate", {"url": url})
            if not cdp.wait_event("Page.loadEventFired", 30):
                print("%-11s FAILED: page did not finish loading" % ("%dx%d" % (w, h)))
                failed = True
                continue
            cdp.drain(args.wait / 1000.0)
            errors = [e["params"]["exceptionDetails"].get("exception", {}).get("description", e["params"]["exceptionDetails"].get("text", "error")).split("\n")[0]
                      for e in cdp.events if e.get("method") == "Runtime.exceptionThrown"]
            shot = {"format": "png"}
            if args.full:
                m = cdp.call("Page.getLayoutMetrics")
                cs = m.get("cssContentSize") or m.get("contentSize")
                shot.update({"captureBeyondViewport": True, "clip": {"x": 0, "y": 0, "width": w, "height": max(h, cs["height"]), "scale": 1}})
            data = cdp.call("Page.captureScreenshot", shot)["data"]
            name = "%s-%dx%d%s%s.png" % (base, w, h, "-still" if args.still else "", "-wide" if args.wide_fonts else "")
            out = os.path.abspath(os.path.join(args.out, name))
            with open(out, "wb") as fh:
                fh.write(base64.b64decode(data))
            print("%-11s %s" % ("%dx%d" % (w, h), out))
            if args.check:
                res = cdp.call("Runtime.evaluate", {"expression": PROBE % json.dumps(args.cards), "returnByValue": True})
                value = res.get("result", {}).get("value") or {}
                problems, st = report(value, errors)
                if value.get("w") != w or value.get("h") != h:
                    problems.append("viewport came out %sx%s, not %dx%d" % (value.get("w"), value.get("h"), w, h))
                if args.soak and isinstance(st, (str, list)):
                    end, runs, stale = time.time() + args.soak, 0, []
                    while time.time() < end and not stale:
                        cdp.drain(2)
                        runs += 1
                        r2 = cdp.call("Runtime.evaluate", {"expression": "window.Board && Board.selfTest ? Board.selfTest() : null", "returnByValue": True})
                        v2 = r2.get("result", {}).get("value")
                        if isinstance(v2, list) and v2:
                            stale = v2
                    errs2 = [e for e in cdp.events if e.get("method") == "Runtime.exceptionThrown"]
                    if stale:
                        problems.append("soak: after %d checks (%ds): %s" % (runs, runs * 2, "; ".join(str(x) for x in stale[:3])))
                    elif len(errs2) > len(errors):
                        problems.append("soak: JS errors during soak")
                    else:
                        st = (st if isinstance(st, str) else "") + " (held for %d s)" % args.soak
                    with open(out, "wb") as fh:   # the screenshot shows the board after the soak
                        fh.write(base64.b64decode(cdp.call("Page.captureScreenshot", shot)["data"]))
                if problems:
                    failed = True
                    for p in problems:
                        print("            FAIL " + p)
                else:
                    print("            ok   no overflow%s, no overlaps, no JS errors%s" % (
                        ", fits one screen" if value.get("oneScreen") else "", (", " + st) if isinstance(st, str) else ""))
    except (RuntimeError, ConnectionError, OSError) as e:
        print("shoot.py: %s" % e, file=sys.stderr)
        failed = True
    finally:
        if cdp:
            cdp.close()
        if proc:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
        shutil.rmtree(profile, ignore_errors=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
