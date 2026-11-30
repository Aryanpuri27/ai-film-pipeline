"""LTX-2.5 image-to-video on Modal GPUs for the Ubar film.

  modal run ltx_modal.py::download                          # once: HF -> Modal volume (~71 GB)
  modal run ltx_modal.py::test --shot s06_caravan           # one clip, prints timing
  modal run ltx_modal.py::batch --ids s01_earth,s02_shuttle # many clips in parallel
"""
import json, os, subprocess, time
from pathlib import Path
import modal

app = modal.App("ubar-ltx")
vol = modal.Volume.from_name("ltx-models", create_if_missing=True)
M = "/models"
LTX_COMMIT = "main"

image = (
    modal.Image.from_registry("nvidia/cuda:12.8.1-cudnn-devel-ubuntu22.04", add_python="3.12")
    .apt_install("git", "ffmpeg", "libgl1")
    .pip_install("uv", "huggingface_hub[hf_transfer]")
    .run_commands(
        f"git clone https://github.com/Lightricks/LTX-2.git /ltx && cd /ltx && git checkout {LTX_COMMIT}",
        "cd /ltx && uv pip install --system ./packages/ltx-core ./packages/ltx-pipelines",
    )
    .env({"HF_HUB_ENABLE_HF_TRANSFER": "1"})
)

FILES = [
    "diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors",
    "text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors",
    "vae/ltx-2.5-video-vae-conv-bf16.safetensors",
    "vae/ltx-2.5-audio-vae-bf16.safetensors",
    "latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors",
]


@app.function(image=image, volumes={M: vol}, secrets=[modal.Secret.from_name("huggingface")], timeout=3 * 3600, cpu=4)
def download():
    from huggingface_hub import hf_hub_download
    for f in FILES:
        t = time.time()
        hf_hub_download("Lightricks/LTX-2.5", f, local_dir=f"{M}/ltx-2.5", token=os.environ["HF_TOKEN"])
        print(f, f"{time.time()-t:.0f}s", flush=True)
    vol.commit()


@app.function(image=image, volumes={M: vol}, gpu="H100", timeout=3600)
def gen(img: bytes, prompt: str, seed: int = 11, w: int = 1920, h: int = 1088, frames: int = 121, icrf: int = 15) -> tuple[bytes, float]:
    p = Path("/tmp/in.png"); p.write_bytes(img); out = "/tmp/out.mp4"; m = f"{M}/ltx-2.5"
    t = time.time()
    subprocess.run(["python", "-m", "ltx_pipelines.distilled",
                    "--transformer-path", f"{m}/{FILES[0]}", "--text-encoder-path", f"{m}/{FILES[1]}",
                    "--video-vae-path", f"{m}/{FILES[2]}", "--audio-vae-path", f"{m}/{FILES[3]}",
                    "--spatial-upsampler-path", f"{m}/{FILES[4]}", "--quantization", "fp8-cast",
                    "--image", str(p), "0", "1.0", str(icrf),
                    "--width", str(w), "--height", str(h), "--num-frames", str(frames),
                    "--seed", str(seed), "--prompt", prompt, "--output-path", out], check=True, cwd="/ltx")
    return Path(out).read_bytes(), time.time() - t


def _prep(shot: dict, w: int, h: int) -> bytes:
    """crop the shot's still to w:h and resize (runs locally)."""
    import io
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(UBAR / shot["img"]).convert("RGB"); W0, H0 = im.size; a = w / h
    if W0 / H0 > a: nw = int(H0 * a); im = im.crop(((W0 - nw) // 2, 0, (W0 - nw) // 2 + nw, H0))
    else: nh = int(W0 / a); im = im.crop((0, (H0 - nh) // 2, W0, (H0 - nh) // 2 + nh))
    b = io.BytesIO(); im.resize((w, h), Image.LANCZOS).save(b, "PNG"); return b.getvalue()


UBAR = Path(os.environ.get("FILM_DIR", "film")).resolve()   # your film folder: shots.json, stills/, clips/
OUT = UBAR / "tests"


@app.local_entrypoint()
def test(shot: str = "s06_caravan", seed: int = 11):
    s = {x["id"]: x for x in json.load(open(UBAR / "shots.json"))}[shot]
    OUT.mkdir(exist_ok=True); t = time.time()
    data, gpu_s = gen.remote(_prep(s, 1920, 1088), s["p"], seed)
    (OUT / f"{shot}_{seed}.mp4").write_bytes(data)
    print(f"{shot}: generate {gpu_s:.0f}s, total incl. cold start {time.time()-t:.0f}s")


@app.local_entrypoint()
def batch(ids: str = "", seed: int = 11):
    shots = json.load(open(UBAR / "shots.json")); want = [i for i in ids.split(",") if i]
    todo = [s for s in shots if (not want or s["id"] in want) and not (OUT / f"{s['id']}_{seed}.mp4").exists()]
    OUT.mkdir(exist_ok=True)
    args = [(_prep(s, 1920, 1088), s["p"], seed) for s in todo]
    for s, (data, gpu_s) in zip(todo, gen.starmap(args)):
        (OUT / f"{s['id']}_{seed}.mp4").write_bytes(data); print(s["id"], f"{gpu_s:.0f}s", flush=True)


@app.local_entrypoint()
def chapter(ch: str = "ch4", seed: int = 11, frames: int = 145, only: str = ""):
    """All model=='ltx' shots of a chapter in parallel: ubar/<ch>/stills/<id>.png -> ubar/<ch>/clips/<id>.mp4"""
    import io
    from PIL import Image
    base = UBAR / ch; d = json.load(open(base / "shots.json")); out = base / "clips"; out.mkdir(exist_ok=True)
    want = [x for x in only.split(",") if x]
    todo = [s for s in d["shots"] if s["model"] == "ltx" and (not want or s["id"] in want) and not (out / f"{s['id']}.mp4").exists()]
    def img(s):
        im = Image.open(base / "stills" / f"{s['id']}.png").convert("RGB").resize((1920, 1088), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()
    t = time.time(); log = []
    for s, (data, gpu_s) in zip(todo, gen.starmap([(img(s), s["motion"], seed, 1920, 1088, frames) for s in todo], return_exceptions=False)):
        (out / f"{s['id']}.mp4").write_bytes(data); log.append({"id": s["id"], "gpu_s": round(gpu_s, 1)}); print(s["id"], f"{gpu_s:.0f}s", flush=True)
    json.dump({"model": "ltx-2.5", "gpu": "H100", "frames": frames, "wall_s": round(time.time() - t), "clips": log}, open(base / f"clips_ltx_{int(t)}.json", "w"), indent=1)
    print(f"LTX {len(todo)} clips, wall {time.time()-t:.0f}s")
