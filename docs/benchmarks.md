# Benchmarks (30 November 2026)

All numbers measured on one chapter of a documentary: 65 shots, 6 min 17 s of finished film.

## Hardware

| | |
|---|---|
| Local | Apple M-series Mac, 24 GB unified memory, macOS |
| Cloud | Modal, Starter plan (10 concurrent GPUs), H100 80 GB, H200 141 GB, B200 192 GB, L40S 48 GB |

## Generation

| Job | Count | Wall time | GPU time per item | Notes |
|---|---|---|---|---|
| Cast portraits (FLUX.2 Klein 4B, 1024²) | 18 | 274 s | ~1.5 s | after ~80 s model load |
| Shot stills (FLUX.2 Klein 4B, 1920×1088, reference images) | 65 (+5 retries) | 280 s | ~3 s | 1 container |
| LTX-2.5 clips (H100, 1920×1088, 145 frames) | 42 | 350 s | mean 58 s, min 46, max 138 | includes model load per call |
| LTX-2.5 retakes | 2 | 103 s | | |
| MiniMax H3 + HyperFlow (B200, 1344×768, 141 frames) | 23 | 468 s | load 19 s + generate 148 s (min 116, max 209) | H200 unavailable, fell back to B200 |
| Remotion edit render (1080p, OffthreadVideo) | 11,301 frames | 277 s | ≈41 fps | Mac |
| Narration TTS (local) | 20 paragraphs | ~22 min | ~1.1 min / paragraph | Mac |
| Score, ACE-Step (local) | 6 cues × 2 takes | ~20 min | ~3 min / take | Mac |

## Quality review (first pass)

| | Usable | Rate | Typical failure |
|---|---|---|---|
| Stills | 60 / 65 | 92% | period details: modern skyline in a 1930 mirage, gothic cathedral for an Arabian city, T-shirt on a Bedouin |
| LTX-2.5 clips | 40 / 42 | 95% | one meteor became several missile-like streaks; impact read as fireworks |
| H3 clips | 23 / 23 | 100% | none blocking; audio contained invented English dialogue |

## Cost (Modal billing report)

| Item | Cost |
|---|---|
| H3 batch, 23 clips (B200 $8.19 + memory $2.52 + CPU $0.99) | $11.70 |
| LTX batch, 42 clips + 2 retakes | $3.84 |
| FLUX stills and portraits (88 images) | $0.35 |
| Earlier single-clip tests, two 4K upscale tests, downloads | ~$1.17 |
| **Total** | **$17.06** |

≈ $2.50 per finished minute. Projected for a 57-minute film: $80–140 depending on tuning.
