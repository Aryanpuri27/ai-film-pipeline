"""LTX-2.5 image-to-video on Apple Silicon (MLX, int8, --low-ram streaming).
usage: FILM_DIR=film python ltx_mlx_i2v.py [shot ids...]   env: W H F SEED MODE ICRF TAG
shots.json entries: {"id", "img" (path relative to FILM_DIR), "p" (motion prompt)}
"""
import json, os, subprocess, sys, time
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
R = Path(os.environ.get("FILM_DIR", "film")).resolve(); U = R
W, H, F = int(os.environ.get("W", 1024)), int(os.environ.get("H", 576)), int(os.environ.get("F", 121))
SEED, MODE = os.environ.get("SEED", "11"), os.environ.get("MODE", "--distilled")
LTX = Path(os.environ.get("LTX_BIN", "ltx-2-mlx"))          # from github.com/xocialize/ltx-2-mlx
MODEL = Path(os.environ.get("LTX_MODEL", "models/ltx-2.5-mlx-q8"))  # + transformer-distilled.safetensors from ltx-2.5-mlx-ditq8
shots = json.load(open(R / "shots.json")); want = sys.argv[1:]
(R / "in").mkdir(exist_ok=True); (R / "out").mkdir(exist_ok=True)
for s in shots:
    if want and s["id"] not in want: continue
    im = Image.open(U / s["img"]).convert("RGB"); w, h = im.size; a = W / H
    if w / h > a: nw = int(h * a); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else: nh = int(w / a); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    inp = R / "in" / f"{s['id']}.png"; im.resize((W, H), Image.LANCZOS).save(inp)
    out = R / "out" / f"{s['id']}_{SEED}{os.environ.get('TAG', '')}.mp4"
    if out.exists(): continue
    t = time.time()
    r = subprocess.run([str(LTX), "generate", MODE, "--low-ram", "-m", str(MODEL), "-p", s["p"], "--image", str(inp), "0", "1.0", os.environ.get("ICRF", "33"),
                        "-W", str(W), "-H", str(H), "-f", str(F), "--frame-rate", "24", "-s", SEED, "-o", str(out)],
                       capture_output=True, text=True)
    print(s["id"], "ok" if r.returncode == 0 else "FAIL", f"{time.time()-t:.0f}s", flush=True)
    if r.returncode: print(r.stderr[-1500:], flush=True)
