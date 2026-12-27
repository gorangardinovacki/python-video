"""Local word-level transcript of the narration (faster-whisper, CPU, int8). Output: kolaz transcript JSON.

Input is a 16 kHz mono PCM16 working copy, read to a float32 array (works around the PyAV metadata_errors clash)."""
import json
import sys
import wave
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

audio_path = Path(sys.argv[1])
out = Path(sys.argv[2])
with wave.open(str(audio_path), "rb") as wf:
    assert wf.getframerate() == 16000 and wf.getnchannels() == 1
    pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype="<i2")
samples = pcm.astype(np.float32) / 32768.0

model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=8,
                     download_root=str(Path.home() / ".cache" / "kolaz-asr"))
segments, info = model.transcribe(samples, language="sr", beam_size=5, word_timestamps=True,
                                  vad_filter=True, condition_on_previous_text=False)
words, segs = [], []
for seg in segments:
    segs.append({"start": round(seg.start, 2), "end": round(seg.end, 2), "text": seg.text.strip()})
    for w in seg.words or []:
        words.append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
out.write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"language={info.language} duration={len(samples)/16000:.2f}s words={len(words)}")
for s in segs:
    print(f"{s['start']:6.2f}-{s['end']:6.2f}  {s['text']}")
