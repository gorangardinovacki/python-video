"""Pure-core tests: no files, no ffmpeg, no GPU."""
from __future__ import annotations

import copy
import math

import pytest

from kolaz.core import AudioInfo, ScenarioError, evaluate, parse_scenario, prepare, resolve_times
from kolaz.core import camera as cam_math
from kolaz.core import dof as dof_math
from kolaz.core.timeline import TimeCtx, TimeExprError, parse_time
from kolaz.core.validate import check


def scene(layers, camera=None, duration=4, **extra):
    return {"id": "s", "duration": duration, "camera": camera or {}, "layers": layers, **extra}


def timeline(scenes, size=(1080, 1920), fps=30, audio=None, **top):
    data = {"output": {"width": size[0], "height": size[1], "fps": fps}, "scenes": scenes, **top}
    return prepare(resolve_times(parse_scenario(data), audio or {}))


def box(layer_id, z, pos=(0.0, 0.0), **kw):
    return {"id": layer_id, "color": "#888888", "z": z, "pos": list(pos), "screen_width": 0.4, "screen_height": 0.4, **kw}


def layer(state, layer_id):
    p = state.passes[-1]
    return next(l for l in p.layers + p.hidden if l.id == layer_id)


# ------------------------------------------------------------------ layout & parallax


def test_layout_is_independent_of_depth_at_rest():
    tl = timeline([scene([box("far", 30, (0.3, 0.5)), box("mid", 0, (0.3, 0.5)), box("near", -5, (0.3, 0.5))])])
    st = evaluate(tl, 0)
    ref = layer(st, "mid")
    assert ref.cx == pytest.approx(540 + 0.3 * 540) and ref.cy == pytest.approx(960 - 0.5 * 540)
    assert ref.w == pytest.approx(0.4 * 540)
    for name in ("far", "near"):
        l = layer(st, name)
        assert (l.cx, l.cy, l.w, l.h) == pytest.approx((ref.cx, ref.cy, ref.w, ref.h))


def test_near_layers_move_more_than_far_ones():
    cam = {"keyframes": [{"t": 0, "pos": [0, 0, -10]}, {"t": "scene.end", "pos": [0.5, 0, -10], "ease": "linear"}]}
    tl = timeline([scene([box("far", 30), box("mid", 0), box("near", -5)], cam)])
    a, b = evaluate(tl, 0), evaluate(tl, tl.total_frames - 1)
    shift = {n: layer(a, n).cx - layer(b, n).cx for n in ("far", "mid", "near")}
    assert 0 < shift["far"] < shift["mid"] < shift["near"]  # camera right -> content left, near fastest
    # shift is proportional to the plane scale D / (D + z)
    assert shift["near"] / shift["far"] == pytest.approx((10 / 5) / (10 / 40), rel=1e-3)
    # a layer keeps its on-screen size during a pure pan
    assert layer(a, "near").w == pytest.approx(layer(b, "near").w)


def test_dolly_changes_relative_sizes_zoom_does_not():
    dolly = {"keyframes": [{"t": 0, "pos": [0, 0, -10]}, {"t": "scene.end", "pos": [0, 0, -6]}]}
    zoom = {"keyframes": [{"t": 0, "zoom": 1}, {"t": "scene.end", "zoom": 1.6}]}
    layers = [box("far", 30), box("near", -3)]
    for cam, expect_equal in ((dolly, False), (zoom, True)):
        tl = timeline([scene(layers, cam)])
        a, b = evaluate(tl, 0), evaluate(tl, tl.total_frames - 1)
        far_growth = layer(b, "far").w / layer(a, "far").w
        near_growth = layer(b, "near").w / layer(a, "near").w
        assert near_growth > 1 and far_growth > 1
        if expect_equal:
            assert near_growth == pytest.approx(far_growth)
        else:
            assert near_growth > far_growth * 1.5


def test_same_scenario_in_any_aspect_ratio():
    layers = [box("a", 0, (0.5, -0.25))]
    centres = []
    for size in ((1080, 1920), (1920, 1080), (1080, 1080), (3840, 2160)):
        st = evaluate(timeline([scene(layers)], size=size), 0)
        l, r2 = layer(st, "a"), min(size) / 2
        centres.append(((l.cx - size[0] / 2) / r2, (size[1] / 2 - l.cy) / r2, l.w / r2))
    for c in centres:
        assert c == pytest.approx((0.5, -0.25, 0.4))


def test_anchor_pins_a_layer_to_a_frame_edge_in_any_format():
    layers = [box("caption", 0, (0, 0.5), anchor="bottom"), box("logo", 0, (-0.3, -0.3), anchor="top_right")]
    for size in ((1080, 1920), (1920, 1080), (1080, 1080)):
        st = evaluate(timeline([scene(layers)], size=size), 0)
        r2 = min(size) / 2
        caption, logo = layer(st, "caption"), layer(st, "logo")
        assert size[1] - caption.cy == pytest.approx(0.5 * r2)  # always 0.5 units above the bottom edge
        assert caption.cx == pytest.approx(size[0] / 2)
        assert size[0] - logo.cx == pytest.approx(0.3 * r2) and logo.cy == pytest.approx(0.3 * r2)


def test_cover_layer_covers_the_whole_camera_path():
    cam = {"keyframes": [{"t": 0, "pos": [-0.8, -0.3, -12]}, {"t": "scene.end", "pos": [0.8, 0.4, -9], "roll_deg": 6}]}
    bg = {"id": "bg", "text": "x", "z": 25, "fit": "cover"}  # a non-solid layer, so its edges matter
    tl = timeline([scene([bg, box("a", 0)], cam)])
    assert tl.stats["layers"]["s/bg"].cover_need <= 1.0
    for f in range(0, tl.total_frames, 7):
        l = layer(evaluate(tl, f), "bg")
        assert cam_math.cover_factor(l.cx, l.cy, l.w, l.h, l.rot_deg, 1080, 1920) <= 1.0


# ----------------------------------------------------------------------------- focus


def test_depth_of_field_is_asymmetric():
    D = 10.0
    in_focus = dof_math.coc(10, 10, 0.03, D)
    near = dof_math.coc(4, 10, 0.03, D)  # 6 units in front of the focus plane
    far = dof_math.coc(16, 10, 0.03, D)  # 6 units behind it
    assert in_focus == 0 and near > far * 2
    # half the focus distance blurs as much as infinitely far away
    assert dof_math.coc(5, 10, 0.03, D) == pytest.approx(dof_math.coc(1e9, 10, 0.03, D), rel=1e-6)
    assert dof_math.coc(0.5, 10, 0.03, D, max_blur=0.04) == 0.04


def test_rack_focus_moves_the_sharp_plane():
    cam = {"dof": {"aperture": 0.04}, "keyframes": [{"t": 0, "focus_on": "far"}, {"t": "scene.end", "focus_on": "near"}]}
    tl = timeline([scene([box("far", 12), box("near", -4)], cam)])
    a, b = evaluate(tl, 0), evaluate(tl, tl.total_frames - 1)
    assert layer(a, "far").blur_px == 0 and layer(a, "near").blur_px > 5
    assert layer(b, "near").blur_px == 0 and layer(b, "far").blur_px > 2
    assert dof_math.blur_downscale(3.0) == 1 and dof_math.blur_downscale(9.0) == 4 and dof_math.blur_downscale(100) == 8


# ------------------------------------------------------------------------- animation


def test_evaluate_is_a_pure_function_of_the_frame():
    cam = {"drift": {"amp": 0.02}, "move": {"preset": "push_in"}}
    layers = [box("a", 0, wiggle={"rot_deg": 5, "hz": 1}, enter={"preset": "pop", "at": 0.5})]
    tl = timeline([scene(layers, cam)])
    first = evaluate(tl, 40).to_dict()
    for f in (0, 100, 7, 119):
        evaluate(tl, f)
    assert evaluate(tl, 40).to_dict() == first


def test_stop_motion_quantises_layers_but_not_the_camera():
    cam = {"keyframes": [{"t": 0, "pos": [0, 0, -10]}, {"t": "scene.end", "pos": [1, 0, -10], "ease": "linear"}]}
    layers = [box("a", 0, wiggle={"rot_deg": 20, "hz": 1})]
    tl = timeline([scene(layers, cam)], fps=60, style={"stop_motion_fps": 12})
    rots = [layer(evaluate(tl, f), "a").rot_deg for f in range(60)]
    xs = [evaluate(tl, f).passes[0].camera.x for f in range(60)]
    assert len(set(round(r, 6) for r in rots)) <= 12  # held for 5 frames at a time
    assert len(set(round(x, 6) for x in xs)) == 60


def test_enter_and_exit_control_visibility():
    layers = [box("bg", 10), box("a", 0, enter={"preset": "fade", "at": 1.0, "duration": 0.5},
                                 exit={"preset": "cut", "at": 3.0})]
    tl = timeline([scene(layers)])
    assert not layer(evaluate(tl, t=0.5), "a").visible
    assert 0 < layer(evaluate(tl, t=1.2), "a").opacity < 1
    assert layer(evaluate(tl, t=2.0), "a").opacity == 1
    assert not layer(evaluate(tl, t=3.5), "a").visible


def test_draw_order_is_far_to_near():
    tl = timeline([scene([box("near", -3), box("far", 20), box("mid", 0), box("mid2", 0)])])
    assert [l.id for l in evaluate(tl, 0).passes[0].layers] == ["far", "mid", "mid2", "near"]


# ------------------------------------------------------------------ time expressions


AUDIO = {
    "music": AudioInfo("music", "m.wav", 20.0, beats=[0.5 + 0.5 * i for i in range(30)]),
    "vo": AudioInfo("vo", "v.wav", 9.0, start=1.0, role="voiceover",
                    words=[{"word": "Hello,", "start": 1.5, "end": 1.9}, {"word": "camera", "start": 4.0, "end": 4.5},
                           {"word": "camera", "start": 7.0, "end": 7.5}]),
}


@pytest.mark.parametrize("expr,local,expected", [
    (2.5, True, 2.5), ("2.5", True, 2.5), ("50%", True, 3.0), ("scene.end-0.5", True, 5.5),
    ("scene.start", False, 4.0), ("beat:8", False, 4.5), ("beat:8", True, 0.5), ("beat:music:2+0.1", False, 1.6),
    ("scene.beat:0", False, 4.0), ("scene.beat:2", True, 1.0), ("marker:drop", False, 6.5),
    ("audio.end", False, 10.0), ("audio:music.end", False, 20.0), ("audio:vo.start", False, 1.0),
    ("word:hello", False, 1.5), ("word:Camera#1", False, 7.0), ("word:camera - 0.25", False, 3.75),
])
def test_time_expressions(expr, local, expected):
    ctx = TimeCtx(AUDIO, {"drop": 6.5}, scene_start=4.0, scene_end=10.0)
    assert parse_time(expr, ctx, local) == pytest.approx(expected)


@pytest.mark.parametrize("expr,code", [
    ("beat:99", "BEAT_OUT_OF_RANGE"), ("marker:nope", "UNKNOWN_MARKER"), ("word:zebra", "WORD_NOT_FOUND"),
    ("audio:nope.end", "UNKNOWN_TRACK"), ("soon", "BAD_TIME_EXPR"), ("onset:1", "NO_ONSETS"),
])
def test_time_expression_errors_are_specific(expr, code):
    with pytest.raises(TimeExprError) as e:
        parse_time(expr, TimeCtx(AUDIO, {"drop": 6.5}, 4.0, 10.0), True)
    assert e.value.code == code and e.value.hint


def test_scene_end_is_global_and_scenes_play_back_to_back():
    scenes = [
        {"id": "a", "end": "beat:5", "layers": [box("x", 0)]},
        {"id": "b", "end": 7.0, "layers": [box("x", 0)]},
        {"id": "c", "layers": [box("x", 0)]},  # last scene: defaults to audio.end
    ]
    tl = timeline(scenes, audio=AUDIO)
    assert [(s.start, s.end) for s in tl.scenes] == [(0.0, 3.0), (3.0, 7.0), (7.0, 10.0)]
    assert tl.total_frames == 300


# ---------------------------------------------------------------------------- errors


def issues(data, audio=None):
    with pytest.raises(ScenarioError) as e:
        prepare(resolve_times(parse_scenario(data), audio or {}))
    return {i.code: i for i in e.value.issues}


def test_schema_errors_point_at_the_field_and_suggest_a_fix():
    data = {"scenes": [scene([dict(box("a", 0), screen_hieght=1, enter={"preset": "slide"})])]}
    found = issues(data)
    assert found["SCHEMA_UNKNOWN_FIELD"].path == "/scenes/0/layers/0/screen_hieght"
    assert "screen_height" in found["SCHEMA_UNKNOWN_FIELD"].hint
    assert found["SCHEMA_INVALID_CHOICE"].path == "/scenes/0/layers/0/enter/preset"


def test_all_resolution_errors_are_reported_at_once():
    data = {"scenes": [
        scene([box("a", 0), box("a", 1)], {"focus_on": "aa", "keyframes": [{"t": "beat:3", "zoom": 2}]}),
        {"id": "s", "layers": [box("b", 0)]},
    ]}
    found = issues(data)
    assert {"DUPLICATE_ID", "UNKNOWN_LAYER", "NO_BEATS", "DURATION_MISSING"} <= set(found)
    assert found["UNKNOWN_LAYER"].suggested_patch == {"op": "replace", "path": "/scenes/0/camera/focus_on", "value": "a"}
    assert found["DURATION_MISSING"].suggested_patch["path"] == "/scenes/1/duration"


def test_semantic_checks():
    cam = {"keyframes": [{"t": 0, "pos": [0, 0, -10]}, {"t": "scene.end", "pos": [0, 0, -3]}]}
    tl = timeline([scene([box("bg", 20), box("too_close", -5), box("offscreen", 0, (9, 9))], cam)])
    found = {i.code: i for i in check(tl)}
    assert "too_close" in found["LAYER_BEHIND_CAMERA"].message and found["LAYER_BEHIND_CAMERA"].severity == "error"
    assert found["LAYER_NEVER_VISIBLE"].severity == "warning"

    # a pull-out so extreme that the background would have to be enlarged beyond the automatic limit
    far_out = {"keyframes": [{"t": 0, "pos": [0, 0, -10]}, {"t": "scene.end", "pos": [0, 0, -400]}]}
    sheet = {"id": "sheet", "text": "x", "z": 30, "fit": "cover"}
    found = {i.code: i for i in check(timeline([scene([sheet, box("a", 0)], far_out)]))}
    assert found["LAYER_UNDERCOVERS_FRAME"].suggested_patch["path"] == "/scenes/0/layers/0/scale"

    # a background that slides away on purpose is not an error, and is not blown up to compensate
    leaving = dict(sheet, exit={"preset": "slide_to", "dir": "left", "at": 1})
    tl = timeline([scene([box("under", 40), leaving, box("a", 0)])])
    assert "LAYER_UNDERCOVERS_FRAME" not in {i.code for i in check(tl)}
    assert tl.runtimes[0].layers[1].cover_mult == 1.0


def test_odd_dimensions_are_rejected_with_a_patch():
    from kolaz.core.validate import check_output

    sc = parse_scenario({"output": {"width": 1081, "height": 1920}, "scenes": [scene([box("a", 0)])]})
    (issue,) = check_output(sc)
    assert issue.code == "ODD_DIMENSIONS" and issue.suggested_patch["value"] == 1082


def test_example_scenario_is_valid():
    from kolaz.cli import EXAMPLE

    tl = prepare(resolve_times(parse_scenario(copy.deepcopy(EXAMPLE))))
    assert tl.total_frames == 150 and not [i for i in check(tl) if i.severity == "error"]
    assert math.isfinite(evaluate(tl, 75).passes[0].layers[-1].cx)
