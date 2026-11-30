"""Flag generated clips whose audio contains invented speech (H3 and LTX both generate sound).

usage: python clip_audio_check.py clips/*.mp4  -> speech.json
Whisper hallucinates "Thank you." on plain noise, so read the hits by hand: one or two words are
usually noise, a full sentence is a real invented line.
"""
import json, subprocess, sys, tempfile
from pathlib import Path
import mlx_whisper  # pip install mlx-whisper (Apple Silicon)

res = {}
for clip in map(Path, sys.argv[1:]):
    wav = Path(tempfile.gettempdir()) / f"{clip.stem}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(clip), "-vn", "-ac", "1", "-ar", "16000", str(wav)], check=True)
    r = mlx_whisper.transcribe(str(wav), path_or_hf_repo="mlx-community/whisper-large-v3-turbo",
                               no_speech_threshold=0.5, condition_on_previous_text=False)
    speech = " ".join(s["text"].strip() for s in r["segments"] if s.get("no_speech_prob", 1) < 0.5 and len(s["text"].strip()) > 2)
    res[clip.stem] = speech
    if speech: print(f"{clip.stem}: {speech[:100]}")
json.dump(res, open("speech.json", "w"), indent=1)
