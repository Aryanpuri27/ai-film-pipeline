"""FLUX.2 Klein 4B stills on Modal (Apache-2.0 model).

  modal run flux_modal.py::cast  --chapter ch4      # character portraits, 3 seeds each -> ubar/ch4/cast/
  modal run flux_modal.py::stills --chapter ch4     # one still per shot (uses cast/pick.json refs) -> ubar/ch4/stills/
"""
import inspect, io, json, os, time
from pathlib import Path
import modal

app = modal.App("ubar-flux")
vol = modal.Volume.from_name("flux-models", create_if_missing=True)
M = "/models"
REPO = "black-forest-labs/FLUX.2-klein-4B"
image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("torch==2.9.1", index_url="https://download.pytorch.org/whl/cu128")
    .pip_install("diffusers>=0.40.0", "transformers>=4.57", "accelerate", "huggingface_hub", "pillow", "sentencepiece")
    .env({"HF_HOME": f"{M}/hf"})
)


@app.cls(image=image, volumes={M: vol}, gpu="L40S", timeout=3600, scaledown_window=60)
class Flux:
    @modal.enter()
    def load(self):
        import torch
        from diffusers import Flux2KleinPipeline
        t = time.time()
        self.pipe = Flux2KleinPipeline.from_pretrained(REPO, torch_dtype=torch.bfloat16).to("cuda")
        vol.commit()
        self.has_image = "image" in inspect.signature(self.pipe.__call__).parameters
        print(f"loaded in {time.time()-t:.0f}s, image refs supported: {self.has_image}", flush=True)

    @modal.method()
    def run(self, prompt: str, seed: int, w: int = 1920, h: int = 1088, refs: list[bytes] | None = None) -> tuple[bytes, float]:
        import torch
        from PIL import Image
        t = time.time()
        kw = dict(prompt=prompt, width=w, height=h, guidance_scale=1.0, num_inference_steps=4,
                  generator=torch.Generator("cuda").manual_seed(seed))
        if refs and self.has_image:
            kw["image"] = [Image.open(io.BytesIO(r)).convert("RGB") for r in refs]
        im = self.pipe(**kw).images[0]
        b = io.BytesIO(); im.save(b, "PNG")
        return b.getvalue(), time.time() - t


UBAR = Path(os.environ.get("FILM_DIR", "film")).resolve()   # your film folder: shots.json, stills/, clips/


@app.local_entrypoint()
def cast(chapter: str = "ch4"):
    d = json.load(open(UBAR / chapter / "shots.json")); out = UBAR / chapter / "cast"; out.mkdir(exist_ok=True)
    jobs = [(f"portrait photograph, head and shoulders, three-quarter view, {desc}, standing in the Arabian desert, soft natural light, plain background of dunes. {d['look']}", seed, 1024, 1024)
            for k, desc in d["cast"].items() for seed in (1, 2, 3)]
    names = [f"{k}_{seed}" for k in d["cast"] for seed in (1, 2, 3)]
    t = time.time(); f = Flux()
    for n, (png, s) in zip(names, f.run.starmap(jobs)):
        (out / f"{n}.png").write_bytes(png); print(n, f"{s:.1f}s", flush=True)
    print(f"cast: {len(names)} images, wall {time.time()-t:.0f}s")


@app.local_entrypoint()
def stills(chapter: str = "ch4", seed: int = 7, only: str = ""):
    d = json.load(open(UBAR / chapter / "shots.json")); base = UBAR / chapter
    pick = json.load(open(base / "cast/pick.json"))  # {"thomas": "thomas_2", ...}
    out = base / "stills"; out.mkdir(exist_ok=True)
    want = [x for x in only.split(",") if x]
    todo = [s for s in d["shots"] if (not want or s["id"] in want)]
    jobs = []
    for s in todo:
        refs = [(base / "cast" / f"{pick[r]}.png").read_bytes() for r in s["refs"]]
        p = s["still"]
        if s["refs"]:
            p = "Keep the exact face and costume of the person in the reference image" + ("s" if len(refs) > 1 else "") + ". " + p
        jobs.append((p, seed, 1920, 1088, refs or None))
    t = time.time(); f = Flux()
    for s, (png, sec) in zip(todo, f.run.starmap(jobs)):
        (out / f"{s['id']}.png").write_bytes(png); print(s["id"], f"{sec:.1f}s", flush=True)
    print(f"stills: {len(todo)} images, wall {time.time()-t:.0f}s")
