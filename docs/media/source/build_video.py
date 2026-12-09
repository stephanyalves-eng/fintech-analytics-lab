"""Assemble the narrated project video, its subtitles and the app GIFs.

Inputs (all in the repository or produced by the sibling scripts):
- narration clips docs/media/video/source/audio/s1..s6.mp3 (ElevenLabs, voice "Stephany's clone")
- 2x screen captures with element boxes, data/media_work/shots/ (capture_scenes.py)
- app clips data/media_work/clips/*.mp4 (record_apps.py), used for the GIFs

The narration is measured first: each clip is trimmed, sped up to fit the brief, and its pauses are
detected. Subtitle cues and animation beats are snapped to those pauses, then every scene of
scenes.py is rendered frame by frame (30 fps) in headless Chromium and encoded with ffmpeg.

Outputs:
- docs/media/video/fintech_analytics_lab_1080p.mp4 (1920x1080, 30 fps, H.264 + AAC, faststart)
- docs/media/video/fintech_analytics_lab.en.srt and .vtt
- docs/media/gifs/p1_payment_intelligence.gif, p2_tpv_forecasting.gif, p3_ab_testing_lab.gif

    python docs/media/source/build_video.py            # everything
    python docs/media/source/build_video.py --scene 2  # one scene, for review (BUILD/scene_2.mp4)
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import re
import subprocess
import sys
import time
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import scenes  # noqa: E402
from record_apps import WORK, ffmpeg  # noqa: E402

from fintech_lab.shared.browser_cdp import close, open_page  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
MEDIA = ROOT / "docs" / "media"
AUDIO = MEDIA / "video" / "source" / "audio"
CLIPS = WORK / "clips"
SHOTS = WORK / "shots"
BUILD = WORK / "build"
W, H, FPS, RATE = 1920, 1080, 30, 44100
TEMPO = 1.16  # brings the narration inside the 75 s limit of the brief
LEAD, GAP, TAIL = 0.3, 0.15, 0.5  # seconds of silence: before, between and after segments
PRE_ROLL = 0.1  # a scene starts this long before its narration

# Subtitle cues per narration segment, in reading order (text as shown on screen).
CUES = [
    ["Fintech teams make three recurring calls.",
     "Where do payments fail? Where will the quarter close?",
     "Is a checkout change safe to launch?",
     "This lab answers each one with reproducible code",
     "and clearly labeled synthetic data."],
    ["Everything runs locally on Python, SQL and DuckDB,",
     "with fixed seeds, tested pipelines and an explicit denominator for every metric."],
    ["Payment Intelligence reviews 500,000 payment attempts.",
     "Payment success is 80.6%,",
     "and one Brazilian acquirer's technical errors more than double at the evening peak.",
     "Rerouting retries approves more payments in some cases,",
     "but the margin effect is often negative or uncertain."],
    ["The forecasting cockpit froze its champion models before the holdout quarter.",
     "Actual TPV reached 28.1 million.",
     "The budget missed by 35% and the forecast by 20%,",
     "and the one-page report shows both gaps."],
    ["The A/B Testing Lab locks its protocol before any analysis.",
     "Across five scenarios, it recommends launch only when conversion rises 2.7 points",
     "with every guardrail intact,",
     "and it marks a sample ratio mismatch as invalid."],
    ["Fintech Analytics Lab. Synthetic data, real methods.",
     "Signal & Structure."],
]

GIFS = [  # (clip, start, seconds, output)
    ("p1", 8.6, 10.0, "p1_payment_intelligence.gif"),
    ("p2", 0.3, 11.5, "p2_tpv_forecasting.gif"),
    ("p3", 0.2, 15.0, "p3_ab_testing_lab.gif"),
]


def run(*args: str) -> str:
    r = subprocess.run([ffmpeg(), "-hide_banner", *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])
    return r.stderr


# ---------------------------------------------------------------- audio and timing
def prepare_audio() -> list[Path]:
    out = []
    for i in range(1, 7):
        dst = BUILD / f"s{i}.wav"
        trim = "silenceremove=start_periods=1:start_threshold=-45dB"
        run("-y", "-i", str(AUDIO / f"s{i}.mp3"), "-af",
            f"{trim},areverse,{trim},areverse,atempo={TEMPO}",
            "-ar", str(RATE), "-ac", "1", "-sample_fmt", "s16", str(dst))
        out.append(dst)
    return out


def wav_seconds(p: Path) -> float:
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def pauses(p: Path) -> list[float]:
    """Midpoints of the pauses inside a narration clip."""
    log = run("-i", str(p), "-af", "silencedetect=n=-35dB:d=0.12", "-f", "null", "-")
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return [(a + b) / 2 for a, b in zip(starts, ends, strict=False)]


def cue_times(cues: list[str], dur: float, mids: list[float]) -> list[tuple[float, float]]:
    """Split a clip among phrases: estimate by text length, snap boundaries to real pauses."""
    total = sum(len(c) for c in cues)
    bounds, acc = [0.0], 0
    for c in cues[:-1]:
        acc += len(c)
        est = dur * acc / total
        # 1.4 s covers on-screen numerals ("500,000") that are shorter than their spoken form
        near = [m for m in mids if abs(m - est) <= 1.4 and m > bounds[-1] + 0.6]
        bounds.append(min(near, key=lambda m: abs(m - est)) if near else est)
    bounds.append(dur)
    return list(zip(bounds[:-1], bounds[1:], strict=True))


def narration(wavs: list[Path]) -> tuple[Path, list[float], list[float], float]:
    """Join the clips with fixed pauses. Returns (wav, segment starts, durations, total)."""
    starts, durs, frames, t = [], [], bytearray(bytes(int(LEAD * RATE) * 2)), LEAD
    for i, p in enumerate(wavs):
        with wave.open(str(p)) as w:
            data = w.readframes(w.getnframes())
        dur = len(data) / 2 / RATE
        starts.append(t)
        durs.append(dur)
        frames += data
        pad = GAP if i < len(wavs) - 1 else TAIL
        frames += bytes(int(pad * RATE) * 2)
        t += dur + pad
    out = BUILD / "narration.wav"
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(bytes(frames))
    return out, starts, durs, len(frames) / 2 / RATE


def stamp(t: float, sep: str) -> str:
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{sep}{ms % 1000:03d}"


def write_subtitles(timed: list) -> None:
    base = MEDIA / "video" / "fintech_analytics_lab"
    srt = "".join(f"{i}\n{stamp(a, ',')} --> {stamp(b, ',')}\n{t}\n\n"
                  for i, (a, b, t) in enumerate(timed, 1))
    vtt = "WEBVTT\n\n" + "".join(f"{stamp(a, '.')} --> {stamp(b, '.')}\n{t}\n\n"
                                 for a, b, t in timed)
    base.with_name(base.name + ".en.srt").write_text(srt, encoding="utf-8")
    base.with_name(base.name + ".en.vtt").write_text(vtt, encoding="utf-8")


# ---------------------------------------------------------------- scene plan and rendering
def plan(wavs: list[Path], starts: list[float], durs: list[float], total: float) -> list[dict]:
    """Frame-aligned scenes with their beats and cues in scene time."""
    shots = {}
    for f in SHOTS.glob("*.json"):
        meta = json.loads(f.read_text(encoding="utf-8"))
        shots[f.stem] = meta | {"img": str(f.with_suffix(".png"))}
    bounds = [0] + [round((s - PRE_ROLL) * FPS) for s in starts[1:]] + [round(total * FPS)]
    out = []
    for i, (st, dur, p) in enumerate(zip(starts, durs, wavs, strict=True)):
        mids = pauses(p)
        t0 = bounds[i] / FPS
        beats = {name: round(st - t0 + a, 3) for (name, _), (a, _) in
                 zip(scenes.BEATS[i], cue_times([x for _, x in scenes.BEATS[i]], dur, mids),
                     strict=True)}
        cues = [(round(st - t0 + a, 3), round(st - t0 + b, 3), text) for (a, b), text in
                zip(cue_times(CUES[i], dur, mids), CUES[i], strict=True)]
        out.append({"i": i, "f0": bounds[i], "frames": bounds[i + 1] - bounds[i], "t0": t0,
                    "beats": beats, "cues": cues, "shots": shots,
                    "abs_cues": [(t0 + a, t0 + b, t) for a, b, t in cues]})
    return out


async def frame(cdp, t: float) -> bytes:
    """One JPEG frame at scene time t. Headless Chromium occasionally never answers a capture,
    so each try has a deadline and is repeated (a late answer to an old request is ignored)."""
    for _ in range(5):
        try:
            await asyncio.wait_for(cdp.js(f"seek({t:.4f}); true"), 10)
            r = await asyncio.wait_for(
                cdp("Page.captureScreenshot", format="jpeg", quality=92), 10)
            return base64.b64decode(r["data"])
        except TimeoutError:
            print(f"  capture at {t:.2f}s timed out, retrying", flush=True)
    raise RuntimeError(f"capture at {t:.2f}s failed 5 times")


async def render_scene(cdp, sc: dict, last: bool) -> Path:
    n = sc["frames"]
    src = BUILD / f"scene_{sc['i']}.html"
    src.write_text(scenes.page(sc["i"], sc["beats"], sc["cues"], n / FPS, sc["shots"], last),
                   encoding="utf-8")
    print(f"  scene {sc['i']}: loading", flush=True)
    await cdp("Page.navigate", url=src.as_uri())
    await asyncio.sleep(1.5)
    await cdp.js("Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode())])"
                 ".then(() => true)")
    out = BUILD / f"scene_{sc['i']}.mp4"
    enc = subprocess.Popen(
        [ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe",
         "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
         "-vf", "scale=out_range=tv:out_color_matrix=bt709,format=yuv420p",
         "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "18",
         "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709",
         "-color_trc", "bt709", "-r", str(FPS), str(out)], stdin=subprocess.PIPE)
    t_start = time.monotonic()
    for k in range(n):
        enc.stdin.write(await frame(cdp, k / FPS))
        if k % 90 == 0:
            print(f"  scene {sc['i']} frame {k}/{n} ({time.monotonic() - t_start:.0f}s)",
                  flush=True)
    enc.stdin.close()
    if enc.wait():
        raise RuntimeError(f"encoding scene {sc['i']} failed")
    print(f"scene {sc['i']}: {n} frames ({n / FPS:.2f}s)")
    return out


async def render(plan_: list[dict], only: int | None) -> list[Path]:
    """One fresh browser per scene: reusing a tab across scenes made captures stall."""
    parts = []
    for sc in plan_:
        if only is not None and sc["i"] != only:
            continue
        proc, profile, cdp = await open_page(9363, f"videoscene{sc['i']}")
        try:
            await cdp("Emulation.setDeviceMetricsOverride", width=W, height=H,
                      deviceScaleFactor=1, mobile=False)
            await cdp("Emulation.setFocusEmulationEnabled", enabled=True)
            await cdp("Page.bringToFront")
            parts.append(await render_scene(cdp, sc, sc["i"] == len(plan_) - 1))
        finally:
            close(proc, profile)
    return parts


def assemble(parts: list[Path], audio: Path, total: float) -> Path:
    lst = BUILD / "scenes.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    out = MEDIA / "video" / "fintech_analytics_lab_1080p.mp4"
    run("-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(audio),
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
        "-af", f"afade=t=out:st={total - 0.6:.3f}:d=0.6", "-t", f"{total:.3f}",
        "-movflags", "+faststart", str(out))
    return out


def build_gifs() -> None:
    out_dir = MEDIA / "gifs"
    out_dir.mkdir(parents=True, exist_ok=True)
    for clip, start, secs, name in GIFS:
        vf = ("fps=10,scale=960:-1:flags=lanczos,split[a][b];"
              "[a]palettegen=max_colors=128:stats_mode=diff[p];"
              "[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
        run("-y", "-ss", str(start), "-t", str(secs), "-i", str(CLIPS / f"{clip}.mp4"),
            "-vf", vf, "-loop", "0", str(out_dir / name))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scene", type=int, help="render only this scene (0-5) for review")
    ap.add_argument("--no-gifs", action="store_true")
    args = ap.parse_args()
    BUILD.mkdir(parents=True, exist_ok=True)
    wavs = prepare_audio()
    audio, starts, durs, total = narration(wavs)
    plan_ = plan(wavs, starts, durs, total)
    print(f"narration {total:.2f}s, scene starts "
          + ", ".join(f"{sc['t0']:.2f}" for sc in plan_))
    for sc in plan_:
        print(f"  scene {sc['i']} beats", {k: round(v, 2) for k, v in sc["beats"].items()})
    parts = asyncio.run(render(plan_, args.scene))
    if args.scene is not None:
        return
    write_subtitles([c for sc in plan_ for c in sc["abs_cues"]])
    print("video ->", assemble(parts, audio, total))
    if not args.no_gifs:
        build_gifs()
        print("gifs ->", MEDIA / "gifs")


if __name__ == "__main__":
    main()
