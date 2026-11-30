"""MiniMax H3 (+ HyperFlow 8-step) image-to-video, and a 4K upscaler, on Modal.

  modal run h3_modal.py::download                       # once: ~145 GB HF -> Modal volume (no token needed)
  modal run h3_modal.py::test --shot s06_caravan        # one 768p clip -> ubar/i2v/out_modal/
  modal run h3_modal.py::up4k --src <local mp4>         # Real-ESRGAN x4 -> 3840x2160
"""
import io, json, os, subprocess, time
from pathlib import Path
import modal

app = modal.App("ubar-h3")
vol = modal.Volume.from_name("h3-models", create_if_missing=True)
M = "/models"
H3 = "MiniMaxAI/MiniMax-H3"
HF_LORA = "VideoRebirthAI/hyperflow"
PATTERNS = ["*.json", "scheduler/*", "audio_scheduler/*", "processor/*", "tokenizer/*",
            "text_encoder/*", "transformer/*", "vae/*", "audio_vae/*"]

image = (
    modal.Image.from_registry("nvidia/cuda:12.8.1-cudnn-devel-ubuntu22.04", add_python="3.12")
    .apt_install("git", "ffmpeg")
    .pip_install("torch==2.9.1", "torchvision", index_url="https://download.pytorch.org/whl/cu128")
    .pip_install("diffusers>=0.40.0", "transformers>=4.57", "accelerate", "huggingface_hub[hf_transfer]",
                 "av", "pillow", "numpy", "kernels", "spandrel")
    .pip_install("hyperflow-h3[examples] @ git+https://github.com/Video-Rebirth/hyperflow.git")
    .env({"HF_HOME": f"{M}/hf", "HF_HUB_ENABLE_HF_TRANSFER": "1"})
)


@app.function(image=image, volumes={M: vol}, timeout=4 * 3600, cpu=8, memory=16384)
def download():
    from huggingface_hub import snapshot_download
    t = time.time()
    snapshot_download(H3, allow_patterns=PATTERNS); print("H3", f"{time.time()-t:.0f}s", flush=True)
    snapshot_download(HF_LORA); print("hyperflow done", flush=True)
    vol.commit()


@app.function(image=image, volumes={M: vol}, gpu=["H200", "B200"], memory=240 * 1024, cpu=16, timeout=3600)
def gen(img: bytes, prompt: str, seed: int = 11, frames: int = 124) -> tuple[bytes, dict]:
    import torch
    from PIL import Image
    from diffusers import ComponentsManager
    from diffusers.utils.export_utils import encode_video
    from hyperflow_h3 import hyperflow_blocks, load_hyperflow_lora
    os.environ["HF_HUB_OFFLINE"] = "1"
    T = {}; t = time.time()
    manager = ComponentsManager()
    pipe = hyperflow_blocks("fl2va").init_pipeline(H3, components_manager=manager)
    pipe.load_components(dtype=torch.bfloat16)
    load_hyperflow_lora(pipe, HF_LORA)
    manager.enable_auto_cpu_offload(device="cuda", memory_reserve_margin="24GB")
    T["load"] = time.time() - t; t = time.time()
    im = Image.open(io.BytesIO(img)).convert("RGB")
    out = pipe(prompt=prompt, image=im, height=im.height, width=im.width, num_frames=frames,
               generator=torch.Generator().manual_seed(seed), output=["videos", "audio", "sampling_rate"])
    T["generate"] = time.time() - t
    encode_video(out["videos"][0], fps=24, output_path="/tmp/h3.mp4", audio=out["audio"][0], audio_sample_rate=out["sampling_rate"])
    return Path("/tmp/h3.mp4").read_bytes(), T


@app.function(image=image, volumes={M: vol}, gpu="L40S", memory=32768, timeout=3600)
def upscale4k(mp4: bytes, tag: str = "") -> tuple[bytes, float]:
    """Real-ESRGAN per frame -> 3840x2160 (x2plus for >=1600-wide input, else x4plus), x264 CRF 16, video only."""
    import numpy as np, torch, urllib.request
    from spandrel import ModelLoader
    t = time.time()
    Path("/tmp/in.mp4").write_bytes(mp4)
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", "/tmp/in.mp4"], capture_output=True, text=True)
    W, H, R = pr.stdout.strip().split(","); W, H = int(W), int(H)
    k = 2 if W >= 1600 else 4
    name, url = (("RealESRGAN_x2plus.pth", "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth") if k == 2
                 else ("RealESRGAN_x4plus.pth", "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth"))
    w = f"{M}/{name}"
    if not os.path.exists(w):
        urllib.request.urlretrieve(url, w); vol.commit()
    net = ModelLoader().load_from_file(w).model.cuda().half().eval()
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "/tmp/in.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W*k}x{H*k}", "-r", R, "-i", "-",
                            "-vf", "scale=3840:2160:force_original_aspect_ratio=increase:flags=lanczos,crop=3840:2160",
                            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "/tmp/out4k.mp4"], stdin=subprocess.PIPE)
    n = W * H * 3; i = 0
    with torch.no_grad():
        while True:
            b = dec.stdout.read(n)
            if len(b) < n: break
            x = torch.from_numpy(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()).cuda().permute(2, 0, 1)[None].half() / 255
            y = net(x).clamp(0, 1)[0].permute(1, 2, 0).mul(255).round().byte().cpu().numpy()
            enc.stdin.write(y.tobytes()); i += 1
            if i % 100 == 0: print(f"{tag} x{k} frame {i} {time.time()-t:.0f}s", flush=True)
    enc.stdin.close(); enc.wait()
    return Path("/tmp/out4k.mp4").read_bytes(), time.time() - t


UBAR = Path(os.environ.get("FILM_DIR", "film")).resolve()   # your film folder: shots.json, stills/, clips/
OUT = UBAR / "tests"


def _prep(shot: dict, w: int, h: int) -> bytes:
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(UBAR / shot["img"]).convert("RGB"); W0, H0 = im.size; a = w / h
    if W0 / H0 > a: nw = int(H0 * a); im = im.crop(((W0 - nw) // 2, 0, (W0 - nw) // 2 + nw, H0))
    else: nh = int(W0 / a); im = im.crop((0, (H0 - nh) // 2, W0, (H0 - nh) // 2 + nh))
    b = io.BytesIO(); im.resize((w, h), Image.LANCZOS).save(b, "PNG"); return b.getvalue()


@app.local_entrypoint()
def test(shot: str = "s06_caravan", seed: int = 11):
    s = {x["id"]: x for x in json.load(open(UBAR / "shots.json"))}[shot]
    OUT.mkdir(exist_ok=True); t = time.time()
    data, T = gen.remote(_prep(s, 1344, 768), s["p"], seed)
    p = OUT / f"{shot}_{seed}_h3.mp4"; p.write_bytes(data)
    print(f"{p.name}: load {T['load']:.0f}s, generate {T['generate']:.0f}s, wall {time.time()-t:.0f}s")


@app.local_entrypoint()
def up4k(src: str):
    data, s = upscale4k.remote(Path(src).read_bytes())
    p = Path(src).with_name(Path(src).stem + "_4k.mp4"); p.write_bytes(data)
    print(f"{p.name}: {s:.0f}s")


@app.local_entrypoint()
def chapter(ch: str = "ch4", seed: int = 11, frames: int = 141, only: str = ""):
    """All model=='h3' shots of a chapter in parallel -> ubar/<ch>/clips/<id>.mp4"""
    from PIL import Image
    base = UBAR / ch; d = json.load(open(base / "shots.json")); out = base / "clips"; out.mkdir(exist_ok=True)
    want = [x for x in only.split(",") if x]
    todo = [s for s in d["shots"] if s["model"] == "h3" and (not want or s["id"] in want) and not (out / f"{s['id']}.mp4").exists()]
    def img(s):
        im = Image.open(base / "stills" / f"{s['id']}.png").convert("RGB")
        W, H = im.size; nh = int(W / 1.75); im = im.crop((0, (H - nh) // 2, W, (H - nh) // 2 + nh)).resize((1344, 768), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()
    t = time.time(); log = []
    for s, (data, T) in zip(todo, gen.starmap([(img(s), s["motion"], seed, frames) for s in todo])):
        (out / f"{s['id']}.mp4").write_bytes(data); log.append({"id": s["id"], **{k: round(v, 1) for k, v in T.items()}}); print(s["id"], T, flush=True)
    json.dump({"model": "minimax-h3+hyperflow", "gpu": "H200", "frames": frames, "wall_s": round(time.time() - t), "clips": log}, open(base / f"clips_h3_{int(t)}.json", "w"), indent=1)
    print(f"H3 {len(todo)} clips, wall {time.time()-t:.0f}s")


@app.local_entrypoint()
def up4k_film(src: str, parts: int = 20):
    """Split a finished render into parts, upscale all parts in parallel, concat, copy the original audio."""
    import tempfile
    src = Path(src); tmp = Path(tempfile.mkdtemp())
    nf = int(subprocess.check_output(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(src)]))
    fps = 30; per = -(-nf // parts); chunks = []
    for i in range(parts):
        if i * per >= nf: break
        c = tmp / f"p{i:02d}.mp4"   # exact frame ranges -> no drift at the seams
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-an", "-vf", f"select='between(n\\,{i*per}\\,{min(nf, (i+1)*per)-1})',setpts=N/{fps}/TB",
                        "-r", str(fps), "-c:v", "libx264", "-crf", "12", "-preset", "fast", str(c)], check=True)
        chunks.append(c)
    print(f"{nf} frames -> {len(chunks)} parts of {per}", flush=True)
    t = time.time(); secs = []
    for c, (data, s) in zip(chunks, upscale4k.starmap([(c.read_bytes(), c.stem) for c in chunks])):
        (tmp / f"{c.stem}_4k.mp4").write_bytes(data); secs.append(s); print(c.stem, f"{s:.0f}s", flush=True)
    (tmp / "list.txt").write_text("".join(f"file '{tmp}/{c.stem}_4k.mp4'\n" for c in chunks))
    out = src.with_name(src.stem.replace("_1080p", "") + "_4K.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"), "-i", str(src), "-map", "0:v", "-map", "1:a",
                    "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    print(f"{out.name}: parts {parts}, wall {time.time()-t:.0f}s, gpu-s total {sum(secs):.0f}, per part mean {sum(secs)/len(secs):.0f}s")
