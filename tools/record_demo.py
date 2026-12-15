#!/usr/bin/env python3
"""Record a board in headless Chrome and write an animated GIF for the README.

GitHub READMEs cannot run JavaScript, so the motion is shown as a GIF. This tool
loads the board at an exact viewport, records the screen through the DevTools
screencast while it plays a short script of steps (wait, move, click, type,
key), and encodes the frames with gifski (preferred) or ffmpeg.

    python3 tools/record_demo.py examples/grid-ops/index.html -o docs/images/examples/grid-ops.gif
    python3 tools/record_demo.py skills/dramatic-dashboard-design/templates/board.html -o docs/images/board.gif \\
        --steps "wait:4000; click:.db-tm-tile; wait:1200; type:#dtQ:ssh; wait:1500; key:Escape; wait:1500"

Steps, separated by ";":
    wait:MS                  keep recording
    move:SELECTOR[@N]        glide the demo cursor to the N-th match (default 0)
    click:SELECTOR[@N]       glide there, then a real mouse click
    type:SELECTOR:TEXT       focus the field and type TEXT, one key at a time
    key:NAME                 press a key (Escape, Enter, Tab)

The demo cursor is drawn by the page (headless Chrome has no visible pointer);
it exists only in the recording. Needs gifski or ffmpeg on PATH.
"""
import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "skills", "dramatic-dashboard-design", "scripts"))
sys.dont_write_bytecode = True
import shoot  # noqa: E402

CURSOR_JS = r"""(function () {
  if (document.getElementById('__demoCursor')) return;
  var c = document.createElement('div');
  c.id = '__demoCursor';
  c.style.cssText = 'position:fixed;left:%dpx;top:%dpx;width:24px;height:24px;z-index:2147483647;pointer-events:none;opacity:0;' +
    'transition:left .75s cubic-bezier(.45,0,.2,1),top .75s cubic-bezier(.45,0,.2,1),opacity .3s';
  c.innerHTML = '<svg viewBox="0 0 24 24" width="24" height="24"><path d="M4 2.5l6.8 18.2 2.5-7.3 7.3-2.6z" fill="#fff" stroke="#0b1220" stroke-width="1.5" stroke-linejoin="round"/></svg>';
  document.documentElement.appendChild(c);
  var r = document.createElement('div');
  r.id = '__demoRing';
  r.style.cssText = 'position:fixed;width:34px;height:34px;margin:-17px 0 0 -17px;border:2px solid rgba(255,255,255,.85);border-radius:50%%;z-index:2147483646;pointer-events:none;opacity:0;transform:scale(.3)';
  document.documentElement.appendChild(r);
})()"""

CENTER_JS = r"""(function (sel, n) {
  var e = document.querySelectorAll(sel)[n];
  if (!e) return null;
  var b = e.getBoundingClientRect();
  return { x: Math.round(b.left + Math.min(b.width / 2, 60)), y: Math.round(b.top + Math.min(b.height / 2, 40)) };
})(%s, %d)"""


class Recorder:
    def __init__(self, cdp, frames_dir):
        self.cdp, self.dir, self.frames, self.loaded = cdp, frames_dir, [], False
        self.ack_id = 10 ** 6

    def _handle(self, msg):
        m = msg.get("method")
        if m == "Page.loadEventFired":
            self.loaded = True
        elif m == "Page.screencastFrame":
            p = msg["params"]
            self.ack_id += 1
            self.cdp._send(json.dumps({"id": self.ack_id, "method": "Page.screencastFrameAck", "params": {"sessionId": p["sessionId"]}}))
            if self.loaded:
                path = os.path.join(self.dir, "raw-%05d.png" % len(self.frames))
                with open(path, "wb") as fh:
                    fh.write(base64.b64decode(p["data"]))
                self.frames.append((p["metadata"]["timestamp"], path))

    def flush(self):
        events, self.cdp.events = self.cdp.events, []
        for e in events:
            self._handle(e)

    def pump(self, seconds):
        self.flush()
        end = time.time() + seconds
        self.cdp.sock.settimeout(0.05)
        try:
            while time.time() < end:
                try:
                    msg = self.cdp._recv()
                except OSError:
                    continue
                if "method" in msg:
                    self._handle(msg)
        finally:
            self.cdp.sock.settimeout(30)

    def call(self, method, params=None):
        r = self.cdp.call(method, params)
        self.flush()
        return r


def png_size(path):
    with open(path, "rb") as fh:
        head = fh.read(24)
    return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")


def same_size(frames):
    """Keep the frames of the most common size (a page that resizes mid-recording yields odd frames)."""
    sizes = [png_size(p) for _, p in frames]
    common = max(set(sizes), key=sizes.count)
    return [f for f, s in zip(frames, sizes) if s == common]


def resample(frames, fps, out_dir, start, duration):
    """Turn frames with irregular timestamps into a constant-rate sequence."""
    names, j = [], 0
    for k in range(int(duration * fps)):
        t = start + k / float(fps)
        while j + 1 < len(frames) and frames[j + 1][0] <= t:
            j += 1
        name = os.path.join(out_dir, "f-%05d.png" % k)
        shutil.copyfile(frames[j][1], name)
        names.append(name)
    return names


def encode(names, out, fps, width, quality):
    if shutil.which("gifski"):
        cmd = ["gifski", "--no-sort", "--fps", str(fps), "--width", str(width), "--quality", str(quality), "-o", out] + names
    elif shutil.which("ffmpeg"):
        listing = os.path.join(os.path.dirname(names[0]), "frames.txt")
        with open(listing, "w") as fh:
            fh.write("".join("file '%s'\nduration %f\n" % (n, 1.0 / fps) for n in names))
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", listing, "-vf",
               "scale=%d:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=sierra2_4a:diff_mode=rectangle" % width, out]
    else:
        raise RuntimeError("needs gifski or ffmpeg on PATH")
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="board file or URL (a #hash is kept)")
    ap.add_argument("-o", "--out", required=True, help="output .gif")
    ap.add_argument("--size", default="1512x800", help="viewport, default 1512x800")
    ap.add_argument("--width", type=int, default=960, help="GIF width in px (default 960)")
    ap.add_argument("--fps", type=int, default=12)
    ap.add_argument("--quality", type=int, default=80, help="gifski quality 1-100")
    ap.add_argument("--steps", default="wait:6000", help="the script to play (see above)")
    ap.add_argument("--skip", type=int, default=0, help="ms to drop from the start of the recording")
    ap.add_argument("--poster", type=int, default=0,
                    help="start the GIF this many ms in (the entrance moves to the end of the loop), so the first frame, "
                         "which GitHub shows to viewers with reduced motion, is the finished board")
    ap.add_argument("--chrome")
    args = ap.parse_args(argv)

    (w, h), = shoot.parse_sizes(args.size)
    chrome = shoot.find_chrome(args.chrome)
    if not chrome:
        print("record_demo.py: no Chrome, Edge or Chromium found", file=sys.stderr)
        return 2
    work = tempfile.mkdtemp(prefix="record-demo-")
    proc = None
    try:
        proc, port = shoot.start_browser(chrome, os.path.join(work, "profile"))
        cdp = shoot.CDP(shoot.page_ws(port))
        rec = Recorder(cdp, work)
        rec.call("Page.enable")
        rec.call("Runtime.enable")
        rec.call("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": False})
        rec.call("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "no-preference"}]})
        rec.call("Page.startScreencast", {"format": "png", "everyNthFrame": 1, "maxWidth": w, "maxHeight": h})
        rec.call("Page.navigate", {"url": shoot.target_url(args.target)})
        end = time.time() + 30
        while not rec.loaded and time.time() < end:
            rec.pump(0.1)
        rec.call("Runtime.evaluate", {"expression": CURSOR_JS % (int(w * .62), int(h * .78))})
        shown = False
        for step in [s.strip() for s in args.steps.split(";") if s.strip()]:
            kind, _, rest = step.partition(":")
            if kind == "wait":
                rec.pump(int(rest) / 1000.0)
            elif kind in ("move", "click"):
                sel, _, n = rest.partition("@")
                pt = rec.call("Runtime.evaluate", {"expression": CENTER_JS % (json.dumps(sel), int(n or 0)), "returnByValue": True}).get("result", {}).get("value")
                if not pt:
                    raise RuntimeError("step %r: no element matches" % step)
                if not shown:
                    rec.call("Runtime.evaluate", {"expression": "document.getElementById('__demoCursor').style.opacity = 1"})
                    rec.pump(0.35)
                    shown = True
                rec.call("Runtime.evaluate", {"expression": "(function(c){c.style.left='%dpx';c.style.top='%dpx'})(document.getElementById('__demoCursor'))" % (pt["x"] - 4, pt["y"] - 2)})
                rec.call("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": pt["x"], "y": pt["y"]})
                rec.pump(0.85)
                if kind == "click":
                    rec.call("Runtime.evaluate", {"expression": "(function(r){r.style.transition='none';r.style.left='%dpx';r.style.top='%dpx';r.style.opacity=1;r.style.transform='scale(.3)';r.offsetWidth;r.style.transition='transform .45s ease-out, opacity .45s ease-out';r.style.transform='scale(1.4)';r.style.opacity=0})(document.getElementById('__demoRing'))" % (pt["x"], pt["y"])})
                    for t in ("mousePressed", "mouseReleased"):
                        rec.call("Input.dispatchMouseEvent", {"type": t, "x": pt["x"], "y": pt["y"], "button": "left", "clickCount": 1})
                    rec.pump(0.3)
            elif kind == "type":
                sel, _, text = rest.partition(":")
                rec.call("Runtime.evaluate", {"expression": "(function(e){e && e.focus()})(document.querySelector(%s))" % json.dumps(sel)})
                for ch in text:
                    rec.call("Input.insertText", {"text": ch})
                    rec.pump(0.11)
            elif kind == "key":
                code = {"Escape": 27, "Enter": 13, "Tab": 9}.get(rest, 0)
                for t in ("keyDown", "keyUp"):
                    rec.call("Input.dispatchKeyEvent", {"type": t, "key": rest, "code": rest, "windowsVirtualKeyCode": code})
                rec.pump(0.1)
            else:
                raise RuntimeError("unknown step %r" % step)
        rec.call("Page.stopScreencast")
        rec.pump(0.2)
        rec.frames = same_size(rec.frames)
        if len(rec.frames) < 2:
            raise RuntimeError("no frames recorded")
        start = rec.frames[0][0] + args.skip / 1000.0
        duration = rec.frames[-1][0] - start
        names = resample(rec.frames, args.fps, work, start, duration)
        k = min(len(names) - 1, int(args.poster / 1000.0 * args.fps))
        names = names[k:] + names[:k]
        encode(names, os.path.abspath(args.out), args.fps, args.width, args.quality)
        print("%s  %d frames, %.1f s, %.1f MB" % (args.out, len(names), duration, os.path.getsize(args.out) / 1e6))
        return 0
    except subprocess.CalledProcessError as e:
        print("record_demo.py: %s failed with exit code %d" % (os.path.basename(e.cmd[0]), e.returncode), file=sys.stderr)
        return 1
    except (RuntimeError, OSError) as e:
        print("record_demo.py: %s" % e, file=sys.stderr)
        return 1
    finally:
        if proc:
            proc.kill()
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
