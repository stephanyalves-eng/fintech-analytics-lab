# Media: Fintech Analytics Lab

Everything here is generated from the repository. Data shown is synthetic and labeled as such.
Visuals follow SA Design System 2.0 (`shared/design_tokens/`); the logo is the original C2 file.

| File | Use | Spec |
|---|---|---|
| `video/fintech_analytics_lab_1080p.mp4` | Project video (LinkedIn, Peerlist) | 73.90 s, 1920x1080, 30 fps, H.264 High + AAC, faststart, burned-in English subtitles |
| `video/fintech_analytics_lab.en.srt`, `.en.vtt` | Separate subtitle files | 22 cues, timed to pauses in the narration |
| `video/thumbnail_1920x1080.png` | Video thumbnail (LinkedIn, Peerlist) | 1920x1080 |
| `video/narration_script.md` | Narration text and the report each number comes from | |
| `cover/cover_devto_1000x420.png` | dev.to cover | 1000x420 |
| `cover/cover_medium_1400x788.png` | Medium cover | 1400x788 |
| `gifs/p1_payment_intelligence.gif` | P1 in use (acquirer tab, error by hour) | 960 px, 10 fps, 10 s |
| `gifs/p2_tpv_forecasting.gif` | P2 in use (closing, forecast tab) | 960 px, 10 fps, 11.5 s |
| `gifs/p3_ab_testing_lab.gif` | P3 in use (results, decision, SRM marked invalid) | 960 px, 10 fps, 15 s |

## Video structure

Six animated scenes, each timed to the narration (elements enter on the phrase that names them):

1. Opening: title, then one card per app as its question is spoken, each with a mini chart of real
   project numbers (authorization by acquirer, TPV actual vs plans, conversion lift CI).
2. How the lab is built: four steps appear one by one (local stack, fixed seeds, tested pipelines,
   explicit denominators).
3. Payment Intelligence: real 2x screens with camera zoom and highlight on 500,000 attempts and 80.6%
   success, then the BR technical-error peak (2.44x); an animated chart of the rerouting scenario
   (approvals up, contribution CI negative or crossing zero).
4. Forecasting: timeline of the frozen champions and the T4 holdout, zoom on actual TPV, then the
   executive one-pager with the budget (-34.6%) and forecast (-20.4%) gaps highlighted.
5. A/B Testing Lab: protocol lock, the five scenarios and their decisions, the +2.74 p.p. lift with
   its CI, guardrails 5 of 5, and the SRM scenario marked INVALID.
6. Closing card with Signal & Structure.

Every number comes from a committed report (sources in `video/narration_script.md`). Screens are
real captures of the running dashboards; boxes and zoom targets are measured from the page DOM.

## Rebuild

Needs the project `.venv`, Edge or Chrome, and ffmpeg (`FFMPEG` env var or `pip install imageio-ffmpeg`).
On machines with little free RAM, run one dashboard at a time with `OPENBLAS_NUM_THREADS=1`.

```powershell
python docs/media/source/render_stills.py          # thumbnail and covers (the opening scene, settled)
python -m fintech_lab.p1_payments.cli dashboard --port 8501
python docs/media/source/record_apps.py p1          # GIF footage; repeat with P3 :8502 (p3) and P2 :8503 (p2)
python docs/media/source/capture_scenes.py p1       # 2x screens + element boxes; also p2, p3, onepager
python docs/media/source/build_video.py             # MP4, SRT/VTT, GIFs (--scene N to review one scene)
```

`record_apps.py` and `capture_scenes.py` write to `data/media_work/` (not versioned).
`scenes.py` holds the six scenes as HTML pages with a deterministic `seek(t)`; `build_video.py`
measures the narration, snaps beats and subtitles to its pauses, renders every frame in headless
Chromium, and encodes with ffmpeg. Rendering takes a few minutes; close other apps if RAM is low.
