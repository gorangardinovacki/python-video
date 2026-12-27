"""A layer that is visible for a single frame must still be measured, or it is rasterized far too small."""
import json

from kolaz import resolve
from kolaz.core.evaluate import _survey


def test_layer_visible_for_one_frame_is_measured(tmp_path):
    layers = [{"id": f"n{i}", "color": "#FFFFFF", "pos": [0, 0], "screen_width": 0.5, "screen_height": 0.5,
               "enter": {"preset": "cut", "at": i / 30}, "exit": {"preset": "cut", "at": (i + 1) / 30}} for i in range(1, 8)]
    doc = {"version": "1.0", "output": {"width": 540, "height": 960, "fps": 30, "path": "x.mp4"},
           "scenes": [{"id": "a", "duration": 1, "layers": layers}]}
    path = tmp_path / "s.json"
    path.write_text(json.dumps(doc), encoding="utf-8")
    stats = _survey(resolve(str(path)))["layers"].values()
    assert len(stats) == 7
    assert all(s.max_h_px > 100 for s in stats)
