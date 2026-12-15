#!/usr/bin/env python3
"""Render the README banner (docs/banner/banner.html) to docs/images/banner.png.

The page background stays transparent, so the banner's rounded corners sit
cleanly on GitHub's light and dark themes. Uses the Chrome already installed,
through the same DevTools client as shoot.py.

    python3 tools/render_banner.py
    python3 tools/render_banner.py --src docs/banner/banner.html --out docs/images/banner.png --size 1280x380 --scale 2
"""
import argparse
import base64
import os
import shutil
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "dramatic-dashboard", "scripts"))
import shoot  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--src", default=os.path.join(ROOT, "docs", "banner", "banner.html"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "banner.png"))
    ap.add_argument("--size", default="1280x380", help="CSS pixels, WIDTHxHEIGHT (default %(default)s)")
    ap.add_argument("--scale", type=float, default=2, help="device scale factor (default %(default)s)")
    ap.add_argument("--chrome", help="path to a Chrome/Chromium/Edge binary")
    args = ap.parse_args()
    w, h = (int(v) for v in args.size.lower().split("x"))

    profile = tempfile.mkdtemp(prefix="banner-")
    proc, port = shoot.start_browser(args.chrome or shoot.find_chrome(), profile)
    try:
        cdp = shoot.CDP(shoot.page_ws(port))
        cdp.call("Page.enable")
        cdp.call("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": args.scale, "mobile": False})
        cdp.call("Emulation.setDefaultBackgroundColorOverride", {"color": {"r": 0, "g": 0, "b": 0, "a": 0}})
        cdp.call("Page.navigate", {"url": shoot.target_url(args.src)})
        cdp.wait_event("Page.loadEventFired", 20)
        cdp.drain(1)
        png = base64.b64decode(cdp.call("Page.captureScreenshot", {"format": "png"})["data"])
        with open(args.out, "wb") as f:
            f.write(png)
        print("%s  %d x %d, %.0f KB" % (os.path.relpath(args.out), w * args.scale, h * args.scale, len(png) / 1024))
    finally:
        proc.kill()
        shutil.rmtree(profile, ignore_errors=True)


if __name__ == "__main__":
    main()
