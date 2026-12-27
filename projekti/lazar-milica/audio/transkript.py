import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(raw, dtype=np.float32)
model = WhisperModel("small", device="cpu", compute_type="int8")
segs, info = model.transcribe(audio, language="sr", beam_size=5, word_timestamps=True, vad_filter=True, condition_on_previous_text=False)
words, segments = [], []
for s in segs:
    segments.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()})
    for w in (s.words or []):
        words.append({"word": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)})
json.dump(words, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(segments, open(out.replace(".words.json", ".segments.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("lang", info.language, "duration", round(len(audio) / 16000, 2), "words", len(words), "segments", len(segments))
for s in segments:
    print(f"{s['start']:6.2f}-{s['end']:6.2f}  {s['text']}")
