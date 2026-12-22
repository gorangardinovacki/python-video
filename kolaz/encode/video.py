"""Encoding: raw RGB frames -> ffmpeg -> MP4, plus an ffprobe quality check.

Usable on its own:

    with VideoWriter("out.mp4", 1080, 1920, 30, audio="mix.wav") as w:
        for frame in frames:      # uint8 HxWx3
            w.write(frame)
"""
from __future__ import annotations

import queue
import subprocess
import tempfile
import threading
from pathlib import Path
from typing import Any

import numpy as np

from ..core.errors import EnvError, Issue
from ..tools import binary, encoder_usable, encoders, ffprobe

_CODECS = {
    "h264": ("libx264", "h264"),
    "h265": ("libx265", "hevc"),
    "h264_nvenc": ("h264_nvenc", "h264"),
    "hevc_nvenc": ("hevc_nvenc", "hevc"),
}


def _double(rate: str) -> str:
    return f"{float(rate[:-1]) * 2:g}{rate[-1]}"


def check_encoder(codec: str) -> None:
    """Raise EnvError now if the codec's encoder cannot be opened, instead of failing mid-render."""
    enc = _CODECS[codec][0]
    ok, reason = encoder_usable(enc)
    if not ok:
        hint = "Use output.codec 'h264' (software libx264)."
        if enc.endswith("_nvenc"):
            hint += " NVENC needs an NVIDIA GPU and a driver recent enough for this ffmpeg build."
        raise EnvError(Issue("ENCODER_NOT_USABLE", f"Encoder '{enc}' (output.codec '{codec}') cannot be used: {reason}",
                             "/output/codec", hint=hint,
                             suggested_patch={"op": "replace", "path": "/output/codec", "value": "h264"}))


def encoder_args(codec: str, crf: int, fast: bool, max_bitrate: str | None = None) -> list[str]:
    enc, family = _CODECS[codec]
    if enc not in encoders():
        raise EnvError(Issue(
            "ENCODER_NOT_AVAILABLE", f"This ffmpeg build has no '{enc}' encoder.",
            "/output/codec", hint="Use output.codec 'h264' (libx264), or install an ffmpeg build with that encoder."))
    if enc.endswith("_nvenc"):
        args = ["-c:v", enc, "-preset", "p4" if fast else "p6", "-rc", "vbr", "-cq", str(crf), "-b:v", "0"]
    else:
        args = ["-c:v", enc, "-preset", "veryfast" if fast else "medium", "-crf", str(crf)]
    if max_bitrate:
        args += ["-maxrate", max_bitrate, "-bufsize", _double(max_bitrate)]
    if family == "hevc":
        args += ["-tag:v", "hvc1"]  # so QuickTime/iOS play it
    return args


class VideoWriter:
    """Feeds frames to ffmpeg on a background thread so encoding does not block rendering."""

    def __init__(self, path: Path | str, width: int, height: int, fps: float, codec: str = "h264", crf: int = 18,
                 audio: Path | str | None = None, audio_bitrate: str = "192k", fast: bool = False,
                 max_bitrate: str | None = None):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.width, self.height = width, height
        self.frames = 0
        fps_s = f"{fps:.6f}".rstrip("0").rstrip(".")
        cmd = [binary("ffmpeg"), "-y", "-hide_banner", "-loglevel", "error",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", fps_s, "-i", "-"]
        if audio is not None:
            cmd += ["-i", str(audio)]
        cmd += ["-map", "0:v:0"]
        if audio is not None:
            cmd += ["-map", "1:a:0", "-c:a", "aac", "-b:a", audio_bitrate, "-ar", "48000"]
        cmd += ["-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,"
                       "setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709"]
        cmd += encoder_args(codec, crf, fast, max_bitrate)
        cmd += ["-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709",
                "-color_trc", "bt709", "-movflags", "+faststart", str(self.path)]
        self.cmd = cmd
        self._log = tempfile.TemporaryFile()
        self._proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=self._log)
        self._queue: queue.Queue = queue.Queue(maxsize=8)
        self._error: BaseException | None = None
        self._thread = threading.Thread(target=self._pump, daemon=True)
        self._thread.start()

    def _pump(self) -> None:
        try:
            while True:
                item = self._queue.get()
                if item is None:
                    break
                if self._error is None:
                    self._proc.stdin.write(item)  # type: ignore[union-attr]
        except BaseException as e:  # broken pipe when ffmpeg dies
            self._error = e
            while self._queue.get() is not None:
                pass

    def write(self, frame: np.ndarray) -> None:
        if frame.shape != (self.height, self.width, 3) or frame.dtype != np.uint8:
            raise ValueError(f"frame must be uint8 {self.height}x{self.width}x3, got {frame.dtype} {frame.shape}")
        if self._error is not None:
            self.close()
        self._queue.put(frame.tobytes())
        self.frames += 1

    def close(self) -> None:
        if self._proc is None:
            return
        self._queue.put(None)
        self._thread.join()
        try:
            self._proc.stdin.close()  # type: ignore[union-attr]
        except OSError:
            pass
        code = self._proc.wait()
        self._log.seek(0)
        log = self._log.read().decode(errors="replace").strip()
        self._log.close()
        self._proc = None  # type: ignore[assignment]
        if code != 0 or self._error is not None:
            detail = log if len(log) <= 900 else f"{log[:500]} ... {log[-350:]}"  # the cause is usually first
            raise EnvError(Issue("ENCODE_FAILED", f"ffmpeg failed (exit code {code}): {detail or self._error}",
                                 hint="Check the output path is writable and the codec is supported "
                                      "(`kolaz doctor` tests the encoders)."))

    def __enter__(self) -> "VideoWriter":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if exc_type is None:
            self.close()
        else:  # do not mask the original error
            try:
                self.close()
            except Exception:
                pass


def encode_frames(frames_dir: Path | str, out: Path | str, fps: float, audio: Path | str | None = None,
                  codec: str = "h264", crf: int = 18) -> dict[str, Any]:
    """Encode a folder of numbered image files (sorted by name) into a video."""
    from PIL import Image

    files = sorted(f for f in Path(frames_dir).iterdir() if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".bmp"))
    if not files:
        raise EnvError(Issue("NO_FRAMES", f"No image files in {frames_dir}."))
    with Image.open(files[0]) as im:
        w, h = im.size
    w, h = w - w % 2, h - h % 2
    with VideoWriter(out, w, h, fps, codec, crf, audio) as writer:
        for f in files:
            with Image.open(f) as im:
                writer.write(np.asarray(im.convert("RGB"), dtype=np.uint8)[:h, :w])
    return quality_check(out, fps=fps, frames=len(files))


def quality_check(path: Path | str, fps: float | None = None, frames: int | None = None) -> dict[str, Any]:
    """ffprobe the result and compare it with what was intended."""
    data = ffprobe(path)
    v = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    fmt = data.get("format", {})
    vdur = float(v.get("duration") or fmt.get("duration") or 0.0)
    report: dict[str, Any] = {
        "path": str(path),
        "size_bytes": int(fmt.get("size", 0)),
        "video": {
            "codec": v.get("codec_name"), "width": v.get("width"), "height": v.get("height"),
            "pix_fmt": v.get("pix_fmt"), "fps": v.get("r_frame_rate"), "frames": int(v.get("nb_frames") or 0),
            "duration": round(vdur, 4), "color_space": v.get("color_space"), "color_range": v.get("color_range"),
        },
        "audio": None,
        "problems": [],
    }
    if a is not None:
        adur = float(a.get("duration") or 0.0)
        report["audio"] = {"codec": a.get("codec_name"), "sample_rate": int(a.get("sample_rate", 0)),
                           "channels": a.get("channels"), "duration": round(adur, 4)}
        report["av_offset"] = round(adur - vdur, 4)
        tolerance = 2.0 / fps if fps else 0.08
        if abs(adur - vdur) > max(tolerance, 0.05):
            report["problems"].append(f"audio and video durations differ by {adur - vdur:+.3f}s")
    if frames is not None and report["video"]["frames"] and report["video"]["frames"] != frames:
        report["problems"].append(f"expected {frames} frames, file has {report['video']['frames']}")
    report["ok"] = not report["problems"]
    return report
