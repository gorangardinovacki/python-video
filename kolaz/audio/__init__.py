"""Audio: decode, rhythm analysis, mixing. Usable on its own: `kolaz.audio.analyze(path)`."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from ..core.errors import Issue, KolazError
from ..core.schema import Scenario
from ..core.timeline import AudioInfo
from .analyze import analyze, decode
from .mix import mix

__all__ = ["analyze", "decode", "mix", "gather", "load_transcript"]

_ANALYSIS_VERSION = 2


def _cache_file(cache_dir: Path, path: Path) -> Path:
    st = path.stat()
    tag = hashlib.sha1(f"{path.resolve()}|{st.st_size}|{st.st_mtime_ns}|{_ANALYSIS_VERSION}".encode()).hexdigest()[:16]
    return cache_dir / f"{path.stem}.{tag}.analysis.json"


def analyze_cached(path: Path, cache_dir: Path | None, beats: bool, onsets: bool) -> dict[str, Any]:
    """analyze() with a JSON cache keyed by path, size and mtime."""
    if cache_dir is not None:
        cf = _cache_file(cache_dir, path)
        if cf.exists():
            try:
                data = json.loads(cf.read_text(encoding="utf-8"))
                if (not beats or "beats" in data) and (not onsets or "onsets" in data):
                    return data
            except (OSError, json.JSONDecodeError):
                pass
    data = analyze(path, beats=beats, onsets=onsets)
    if cache_dir is not None:
        cache_dir.mkdir(parents=True, exist_ok=True)
        _cache_file(cache_dir, path).write_text(json.dumps(data), encoding="utf-8")
    return data


def load_transcript(path: Path) -> list[dict[str, Any]]:
    """Word timings from JSON: a list of {"word", "start", "end"} or {"words": [...]}; 'text' is accepted for 'word'."""
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(data, dict):
        data = data.get("words") or [w for seg in data.get("segments", []) for w in seg.get("words", [])]
    words = []
    for w in data or []:
        word = w.get("word", w.get("text"))
        if word is None or "start" not in w:
            continue
        words.append({"word": str(word).strip(), "start": float(w["start"]), "end": float(w.get("end", w["start"]))})
    return words


def gather(scenario: Scenario, cache_dir: Path | None = None) -> tuple[dict[str, AudioInfo], set[str], list[Issue]]:
    """Probe/analyse every audio track. Returns (infos, ids that failed, issues)."""
    from ..assets.probe import missing_file_issue, probe_audio

    infos: dict[str, AudioInfo] = {}
    failed: set[str] = set()
    issues: list[Issue] = []
    for i, tr in enumerate(scenario.audio.tracks):
        base = f"/audio/tracks/{i}"
        p = scenario.resolve_path(tr.src)
        if not p.is_file():
            issues.append(missing_file_issue("ASSET_NOT_FOUND", "Audio file", tr.src, p, f"{base}/src"))
            failed.add(tr.id)
            continue
        try:
            want_beats, want_onsets = "beats" in tr.analyze, "onsets" in tr.analyze
            if want_beats or want_onsets:
                data = analyze_cached(p, cache_dir, want_beats, want_onsets)
            else:
                data = probe_audio(p)
        except KolazError as e:
            for iss in e.issues:
                iss.path = iss.path or f"{base}/src"
            issues += e.issues
            failed.add(tr.id)
            continue
        except Exception as e:
            issues.append(Issue("MEDIA_UNREADABLE", f"Could not read audio '{tr.src}': {e}", f"{base}/src"))
            failed.add(tr.id)
            continue
        info = AudioInfo(
            id=tr.id, path=str(p), duration=float(data["duration"]), start=tr.start, role=tr.role,
            tempo=data.get("tempo"), beat_confidence=data.get("beat_confidence"),
            beats=[round(b + tr.start, 4) for b in data.get("beats", [])],
            onsets=[round(o + tr.start, 4) for o in data.get("onsets", [])],
        )
        if tr.transcript:
            tp = scenario.resolve_path(tr.transcript)
            if not tp.is_file():
                issues.append(missing_file_issue("ASSET_NOT_FOUND", "Transcript", tr.transcript, tp, f"{base}/transcript"))
            else:
                try:
                    info.words = [
                        {"word": w["word"], "start": round(w["start"] + tr.start, 4), "end": round(w["end"] + tr.start, 4)}
                        for w in load_transcript(tp)
                    ]
                    if not info.words:
                        issues.append(Issue(
                            "TRANSCRIPT_EMPTY", f"Transcript '{tr.transcript}' contains no word timings.",
                            f"{base}/transcript",
                            hint='Expected [{"word": "...", "start": 0.0, "end": 0.4}, ...] in track-local seconds.'))
                except Exception as e:
                    issues.append(Issue("TRANSCRIPT_INVALID", f"Could not read transcript '{tr.transcript}': {e}",
                                        f"{base}/transcript",
                                        hint='Expected JSON: [{"word": "...", "start": 0.0, "end": 0.4}, ...].'))
        infos[tr.id] = info
    return infos, failed, issues
