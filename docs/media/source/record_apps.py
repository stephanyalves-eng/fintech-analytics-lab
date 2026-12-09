"""Record the running dashboards (and the P2 one-pager) as 1920x1080 30 fps clips.

Each clip is a real session: a timed storyboard clicks tabs and scrolls inside the page while
frames are captured with their wall-clock time, then ffmpeg rebuilds a constant 30 fps clip that
keeps the real pacing. Nothing is drawn over or edited here.

Needs the three dashboards running (P1 :8501, P3 :8502, P2 :8503) and an ffmpeg binary
(FFMPEG env var, or `pip install imageio-ffmpeg`).

    python docs/media/source/record_apps.py            # all clips
    python docs/media/source/record_apps.py p3         # one clip
"""

from __future__ import annotations

import asyncio
import base64
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from fintech_lab.shared.browser_cdp import close, open_page

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / "data" / "media_work"  # data/ is not versioned
W, H, FPS = 1920, 1080, 30

HELPERS = """
window.__tab = n => [...document.querySelectorAll('[role=tab]')]
  .find(e => e.innerText.trim().startsWith(n))?.click();
window.__radio = n => [...document.querySelectorAll('label')]
  .find(l => l.innerText.trim() === n)?.click();
window.__scroller = () => {
  const c = [document.querySelector('[data-testid="stMain"]'),
             document.querySelector('[data-testid="stAppViewContainer"]'),
             document.scrollingElement];
  return c.find(e => e && e.scrollHeight > e.clientHeight + 5) || document.scrollingElement;
};
window.__scroll = (y, ms) => {           // eased scroll, so motion reads as deliberate
  const el = window.__scroller(), y0 = el.scrollTop, t0 = performance.now();
  const ease = t => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  const step = now => { const t = Math.min(1, (now - t0) / ms);
    el.scrollTop = y0 + (y - y0) * ease(t); if (t < 1) requestAnimationFrame(step); };
  requestAnimationFrame(step);
};
"""

# name: (url, seconds, [(ms, js), ...])
CLIPS = {
    "p1": ("http://localhost:8501", 19, [
        (3500, "__scroll(430, 2500)"), (7200, "__scroll(0, 1200)"),
        (8800, "__tab('Acquirer Performance')"), (12500, "__scroll(560, 3200)")]),
    "p2": ("http://localhost:8503", 12, [
        (2200, "__scroll(400, 2600)"), (6800, "__scroll(0, 1000)"),
        (8200, "__tab('Forecast & intervals')")]),
    "onepager": ((ROOT / "projects/02-tpv-revenue-forecasting/reports/executive_one_pager.html")
                 .as_uri(), 7, [(0, "document.body.style.zoom = '1.45'"),
                                (1500, "window.scrollTo({top: 560, behavior: 'smooth'})")]),
    "p3": ("http://localhost:8502", 16, [
        (1000, "__tab('Results')"), (5000, "__tab('Decision')"), (8600, "__radio('srm')")]),
}


def ffmpeg() -> str:
    exe = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if not exe:
        import imageio_ffmpeg

        exe = imageio_ffmpeg.get_ffmpeg_exe()
    return exe


async def record(name: str) -> Path:
    url, seconds, steps = CLIPS[name]
    frames = WORK / "frames" / name
    shutil.rmtree(frames, ignore_errors=True)
    frames.mkdir(parents=True)
    proc, profile, cdp = await open_page(9371, f"rec_{name}")
    try:
        await cdp("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=1,
                  mobile=False)
        await cdp("Page.navigate", url=url)
        if url.startswith("http"):
            await cdp.settle()
        else:
            await asyncio.sleep(2)
        await cdp.js(HELPERS + "".join(f"setTimeout(() => {{ {js} }}, {ms});"
                                       for ms, js in steps) + "true")
        t0, times, n = time.monotonic(), [], 0
        while (t := time.monotonic() - t0) < seconds:
            r = await cdp("Page.captureScreenshot", format="jpeg", quality=90,
                          optimizeForSpeed=True)
            (frames / f"{n:05d}.jpg").write_bytes(base64.b64decode(r["data"]))
            times.append(t)
            n += 1
    finally:
        close(proc, profile)
    # concat list: each frame lasts until the next one was captured (real pacing)
    times.append(seconds)
    lst = frames / "list.txt"
    lst.write_text("".join(f"file '{i:05d}.jpg'\nduration {times[i + 1] - times[i]:.4f}\n"
                           for i in range(n)) + f"file '{n - 1:05d}.jpg'\n", encoding="utf-8")
    out = WORK / "clips" / f"{name}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-vf", f"fps={FPS},scale={W}:{H},format=yuv420p",
                    "-c:v", "libx264", "-crf", "16", "-preset", "medium", str(out)], check=True)
    print(f"{name}: {n} frames in {seconds}s ({n / seconds:.1f} captured fps) -> {out}")
    return out


async def main(names: list[str]) -> None:
    for n in names:
        await record(n)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or list(CLIPS)))
