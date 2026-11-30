# ai-film-pipeline

Image-to-video pipeline for a photoreal documentary chapter, built on open models:
**FLUX.2 Klein** for stills with consistent characters, **LTX-2.5** and **MiniMax H3 + HyperFlow**
for motion, **Real-ESRGAN** for 4K, **Whisper** for audio QA, and **Remotion** for the edit.
Runs in parallel on [Modal](https://modal.com) GPUs, with a local Apple Silicon path for LTX.

Write-up with charts and the full verdict: **[I made a chapter of a film with AI video. Then I stopped.](https://aryanbuilds.xyz/writing/ai-video-film)**

## Measured performance

| Stage | Hardware | Output | Time per item | Cost per item |
|---|---|---|---|---|
| Still, FLUX.2 Klein 4B + reference image | Modal L40S | 1920×1088 | ~3 s | <$0.01 |
| LTX-2.5 i2v, distilled, int8, `--low-ram` (MLX) | M-series Mac, 24 GB | 1024×576, 5 s | 6.5 min | free |
| LTX-2.5 i2v, same | M-series Mac, 24 GB | 1536×864, 5 s | 15.5 min | free |
| LTX-2.5 i2v, distilled, fp8-cast | Modal H100 | 1920×1088, 6 s | 58 s mean (batch) | $0.087 |
| MiniMax H3 + HyperFlow 8-step | Modal B200 | 1344×768, 5.9 s | 148 s mean (batch) | $0.51 |
| Real-ESRGAN x4plus → 3840×2160 | Modal L40S | 5 s clip | 191–382 s | $0.10–0.20 |

One chapter (65 shots, 6 min 17 s finished): 42 LTX clips in **5.8 min** wall time and 23 H3 clips in
**7.8 min**, on 10 GPUs in parallel. Total cloud bill **$17.06**. Details in [docs/benchmarks.md](docs/benchmarks.md).

## Layout

```
cloud/flux_modal.py      cast portraits + one still per shot, character references
cloud/ltx_modal.py       LTX-2.5 download, single test, parallel chapter batch
cloud/h3_modal.py        MiniMax H3 + HyperFlow, parallel batch, 4K upscaler (frame-exact chunks)
local/ltx_mlx_i2v.py     LTX-2.5 on Apple Silicon via ltx-2-mlx
shotlist/                the shot list for one chapter, as code
qa/clip_audio_check.py   find invented speech in generated audio
edit/build_timeline.py   narration-driven timeline + media for a Remotion edit
```

## Run it

```bash
pip install -r requirements.txt
modal token new
modal secret create huggingface HF_TOKEN=...        # LTX-2.5 is gated (accept the license first)

export FILM_DIR=$PWD/film/ch4                         # holds shots.json, cast/, stills/, clips/
python shotlist/chapter4_empty_quarter.py             # writes shots.json (move it into FILM_DIR)

modal run cloud/ltx_modal.py::download                # once, ~71 GB into a Modal volume
modal run cloud/h3_modal.py::download                 # once, ~145 GB
modal run cloud/flux_modal.py::cast   --chapter ch4   # 3 portraits per character, pick one in cast/pick.json
modal run cloud/flux_modal.py::stills --chapter ch4
modal run cloud/ltx_modal.py::chapter --ch ch4        # every model=="ltx" shot, in parallel
modal run cloud/h3_modal.py::chapter  --ch ch4        # every model=="h3" shot, in parallel
python qa/clip_audio_check.py $FILM_DIR/clips/*.mp4
```

## Notes from running it

- **Give scarce GPUs a fallback.** H200s were unavailable for 16 minutes; `gpu=["H200", "B200"]` started 10 containers in seconds.
- **The Modal Starter plan caps concurrent GPUs at 10.** Billing is per GPU-second, so the cap only changes wall time.
- **Don't over-provision H3.** `memory=240 GiB` and `cpu=16` are only needed for CPU offload on 80 GB cards. On a 192 GB B200 they were ~30% of the H3 bill.
- **LTX on the Mac: lower the image CRF.** The default H.264 round-trip of the input still (CRF 33) throws away detail. `--image still.png 0 1.0 15` keeps it.
- **H3 generates dialogue.** Mute its audio, or check it with `qa/clip_audio_check.py` before use.

## Models and licenses

Code: MIT. The models keep their own licenses. LTX-2.5 uses the LTX-2.x Community License (free under $10M annual revenue).
MiniMax H3 uses the MiniMax H3 Community License (territorial limits: not licensed in the EU, UK, South Korea or US without authorization).
FLUX.2 Klein 4B is Apache-2.0. Real-ESRGAN is BSD-3-Clause.
