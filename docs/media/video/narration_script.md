# Narration script, Fintech Analytics Lab (v1, recorded)

American English. Voice: "Stephany's clone" (ElevenLabs, model eleven_multilingual_v2), one clip per
segment in `source/audio/`. The clips run 86 s raw; `build_video.py` trims edge silence and plays
them at 1.16x so the cut is 73.90 s (brief: 45 to 75 s). Segment timings below are the v1 targets.
Every number below is copied from a committed report; the source is listed under each segment.

## Segments

**S1 · Opening, the business problem (0:00–0:10)**
> Fintech teams make three recurring calls. Where do payments fail? Where will the quarter close? Is a checkout change safe to launch? This lab answers each one with reproducible code and clearly labeled synthetic data.

Visual: title card, then the three app headers in sequence.

**S2 · Methodology (0:10–0:17)**
> Everything runs locally on Python, SQL and DuckDB, with fixed seeds, tested pipelines and an explicit denominator for every metric.

Visual: repository structure, CI run, the "SYNTHETIC DATA" tag.

**S3 · Payment Intelligence (0:17–0:32)**
> Payment Intelligence reviews five hundred thousand payment attempts. Payment success is 80.6 percent, and one Brazilian acquirer's technical errors more than double at the evening peak. Rerouting retries approves more payments in some cases, but the margin effect is often negative or uncertain.

Sources: `projects/01-payment-intelligence/reports/diagnostic_memo.md` (500,000 attempts; ACQ_BR_B peak/off-peak M10 2.44×; scenario S1 Δ contribution CIs), dashboard M02 = 80.6%.

**S4 · TPV and revenue forecasting (0:32–0:47)**
> The forecasting cockpit froze its champion models before the holdout quarter. Actual TPV reached 28.1 million. ("reais" was dropped: the English voice mispronounced it; the BRL unit is on screen.) The budget missed by 35 percent and the forecast by 20, and the one-page report shows both gaps.

Sources: `projects/02-tpv-revenue-forecasting/reports/executive_closing_report.md` and `holdout_t4.md` (actual 28,142,909; budget v1 error −34.6%; forecast error −20.4%).

**S5 · A/B Testing Lab (0:47–1:00)**
> The A/B Testing Lab locks its protocol before any analysis. Across five scenarios, it recommends launch only when conversion rises 2.7 points with every guardrail intact, and it marks a sample ratio mismatch as invalid.

Source: `projects/03-experimentation-lab/reports/experiment_report.md` (positive: LAUNCH, +2.74 p.p. [+1.91, +3.57]; srm: INVALID).

**S6 · Closing (1:00–1:06)**
> Fintech Analytics Lab. Synthetic data, real methods. Signal and Structure.

The name is not spoken (the English voice mispronounced the surname); it stays on the closing card.

Visual: SA logo (original file), project name, repository URL.

## What the narration must not imply

- No real merchants, real payments or realized business impact. All data is synthetic.
- Revenue and margin are estimates marked `[TO VERIFY]` in the reports, so the script does not quote them.

## Audio files

`docs/media/video/source/audio/s1.mp3` to `s6.mp3`, generated on 2026-12-09 from the text above
(1,220 ElevenLabs characters; S4 regenerated without "reais", 238 more). To change a line, regenerate only that segment with the same voice
and model, save it under the same name and rerun `python docs/media/source/build_video.py`.
