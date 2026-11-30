"""Build the Chapter 4 timeline (ch4.json) and copy media into Remotion public/ubar/ch4/."""
import json, os, shutil, subprocess
from pathlib import Path

R = Path(os.environ.get("CHAPTER_DIR", "film/ch4")).resolve(); U = R.parent
PUB = Path(os.environ.get("REMOTION_PUBLIC", "video/public/ch4")).resolve()
for d in ("voice", "clips", "music"): (PUB / d).mkdir(parents=True, exist_ok=True)
dur = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)]))

shots = json.load(open(R / "shots.json"))["shots"]
PARAS = [f"P{i}" for i in range(56, 76)]
LEAD = {"P56": 5.0, "P68": 6.0, "P62": 0.8, "P69": 0.6}       # music-only time before the paragraph (owned by its shots)
GAP = {"P57": 1.5, "P61": 2.0, "P63": 1.5, "P67": 0.4, "P68": 2.0, "P71": 1.5, "P75": 4.0}  # pause after paragraph
MAXSRC = {"c4_02": 4.6, "c4_45": 4.0, "c4_51": 5.4}           # use only the first N s of weak-ending clips
CAPS = {"P58": ("SALALAH, DHOFAR", "December 1930"), "P62": ("ENGLAND", "1930s"), "P64": ("THE EMPTY QUARTER", "1932"),
        "P66": ("WABAR", "Southern Arabia"), "P69": ("SHISR", "1946"), "P72": ("MARIB, YEMEN", "1951"), "P73": ("THE EMPTY QUARTER", "1953")}
MUSIC = [("m07_empty_quarter", "8b0102", "P56", "P57"), ("m04_caravan", "57f1f1", "P58", "P61"), ("m_lawrence", "e249a1", "P62", "P63"),
         ("m07_dark", "4b396c", "P64", "P68"), ("m_well", "cc10ed", "P69", "P71"), ("m10_road", "77a83c", "P72", "P75")]

# narration (loudness-normalised copies)
t = 0.0; paras = []
for k in PARAS:
    t += LEAD.get(k, 0.0)
    src = U / f"voice/{k}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", str(PUB / f"voice/{k}.wav")], check=True)
    d = dur(src); paras.append(dict(id=k, start=round(t, 3), dur=round(d, 3), lead=LEAD.get(k, 0.0))); t += d + GAP.get(k, 0.6)
total = round(t, 2)
P = {p["id"]: p for p in paras}
span = lambda k: (P[k]["start"] - P[k]["lead"], (P[PARAS[PARAS.index(k) + 1]]["start"] - P[PARAS[PARAS.index(k) + 1]]["lead"]) if k != PARAS[-1] else total)

# shots: split each paragraph's span equally among its shots
out = []
for k in PARAS:
    a, b = span(k); ss = [s for s in shots if s["para"] == k]; step = (b - a) / len(ss)
    for i, s in enumerate(ss):
        clip = R / "clips" / f"{s['id']}.mp4"; shutil.copy(clip, PUB / "clips" / clip.name)
        src = min(dur(clip), MAXSRC.get(s["id"], 99)); slot = step
        out.append(dict(id=s["id"], para=k, model=s["model"], a=round(a + i * step, 3), b=round(a + (i + 1) * step, 3), rate=round(min(1.0, src / slot), 3), src=round(src, 2)))

# music: each cue from its first paragraph's span start to its last paragraph's span end
mus = []
for name, take, k0, k1 in MUSIC:
    f = next((U / "music" / name).glob(f"{take}*.wav"))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-af", "areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse", "-ar", "48000", str(PUB / f"music/{name}.wav")], check=True)
    mus.append(dict(name=name, a=span(k0)[0], b=span(k1)[1], len=round(dur(PUB / f"music/{name}.wav"), 2)))

json.dump(dict(total=total, paras=paras, shots=out, music=mus, caps={k: list(v) for k, v in CAPS.items()}),
          open(PUB / "ch4.json", "w"), indent=1)
slow = [f"{s['id']}:{s['rate']}" for s in out if s["rate"] < 0.7]
print(f"total {total:.1f}s ({total/60:.2f} min), {len(out)} shots, slowed<0.7: {slow}")
