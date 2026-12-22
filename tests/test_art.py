"""Built-in illustrations: every kind draws, is deterministic, follows the palette, and works as a layer source."""
from __future__ import annotations

import json
import subprocess
import sys

import cv2
import numpy as np
import pytest
from PIL import Image

from kolaz import ScenarioError, parse_scenario, render_frame, resolve, validate
from kolaz.art import DRAWERS, catalog, describe, render, sheet, spec_of
from kolaz.core.art import ART_KINDS, IconName, art_aspect, parse_path, resolve_palette

from .conftest import base_scenario


def scenario_with(*layers, **overrides) -> dict:
    sc = base_scenario(**overrides)
    sc["scenes"][0]["camera"] = {}
    sc["scenes"][0]["layers"] = list(layers)
    return sc


def issues_of(data: dict):
    with pytest.raises(ScenarioError) as e:
        parse_scenario(data)
    return e.value.issues


def example_art(kind: str):
    return describe(kind)["example_layer"]["art"]


def test_every_kind_has_a_model_a_drawer_and_a_description():
    assert set(DRAWERS) == set(ART_KINDS) == set(catalog()["kinds"])
    for kind, model in ART_KINDS.items():
        info = describe(kind)
        assert model.SUMMARY and info["summary"] == model.SUMMARY
        # the example layer from the catalogue is a valid layer as it stands
        assert parse_scenario(scenario_with(info["example_layer"])).scenes[0].layers[0].kind == "art"


@pytest.mark.parametrize("kind", list(ART_KINDS))
def test_each_kind_draws_at_its_own_proportions_and_is_deterministic(kind):
    art = example_art(kind)
    img = render(art, height=96)
    spec = spec_of(art)
    assert img.dtype == np.uint8 and img.shape[0] == 96 and img.shape[2] == 4
    assert abs(img.shape[1] - 96 * art_aspect(spec)) <= 1
    assert (img[..., 3] > 200).sum() > 20, "nothing was drawn"
    assert np.array_equal(img, render(art, height=96)), "same spec must give the same pixels"


@pytest.mark.parametrize("name", IconName.__args__)
def test_every_icon_draws(name):
    img = render({"kind": "icon", "name": name}, height=64)
    assert (img[..., 3] > 200).mean() > 0.08
    assert (render({"kind": "icon", "name": name, "badge": "ink"}, height=64)[..., 3] > 200).mean() > 0.6


@pytest.mark.parametrize("kind", ["balloon", "skyline", "house", "leaves"])
def test_a_spec_is_the_same_drawing_at_every_size(kind):
    small = render(kind, height=120).astype(np.float32)
    big = render(kind, height=480)
    down = cv2.resize(big, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32)
    assert np.abs(small[..., 3] - down[..., 3]).mean() < 6.0  # same silhouette
    both = (small[..., 3] > 250) & (down[..., 3] > 250)
    assert np.abs(small[..., :3] - down[..., :3])[both].mean() < 9.0  # same colours


def test_seed_gives_variations_and_flip_mirrors():
    a, b = render({"kind": "skyline", "seed": 1}, height=80), render({"kind": "skyline", "seed": 2}, height=80)
    assert not np.array_equal(a, b)
    car = render({"kind": "car", "texture": 0, "jitter": 0}, height=80)
    flipped = render({"kind": "car", "texture": 0, "jitter": 0, "flip": True}, height=80)
    assert np.abs(car[:, ::-1].astype(int) - flipped).mean() < 2.0


def test_colours_are_tokens_that_follow_the_palette():
    def centre(**kw):
        img = render({"kind": "shape", "texture": 0, "jitter": 0, **kw.pop("spec", {})}, height=40, **kw)
        return tuple(int(v) for v in img[20, 20, :3])

    def rgb(hex_):
        return tuple(int(hex_[i : i + 2], 16) for i in (1, 3, 5))

    assert centre() == rgb(resolve_palette("sunset")["c1"])
    assert centre(palette="night") == rgb(resolve_palette("night")["c1"])
    assert centre(spec={"color": "#123456"}, palette="night") == (0x12, 0x34, 0x56)
    assert centre(palette={"base": "day", "colors": ["#0057B8"]}) == (0x00, 0x57, 0xB8)
    # a palette set on the art itself wins over the one passed in (the scenario's)
    assert centre(spec={"palette": "mono"}, palette="night") == rgb(resolve_palette("mono")["c1"])


def test_art_layers_render_in_a_scenario_without_any_file(tmp_path):
    sc = scenario_with(
        {"id": "sky", "art": {"kind": "sky", "sun": [0.5, 0.5]}, "z": 30, "fit": "cover"},
        {"id": "city", "art": {"kind": "skyline", "seed": 3}, "z": 4, "anchor": "bottom", "pos": [0, 0.4], "screen_width": 2.4},
        {"id": "balloon", "art": "balloon", "z": 0, "pos": [0, 0.5], "screen_height": 1.0},
        style={"palette": "day"},
    )
    path = tmp_path / "scenario.json"
    path.write_text(json.dumps(sc), encoding="utf-8")
    report = validate(path)
    assert report["ok"] and not report["warnings"], report
    tl = resolve(path)
    layers = {lr.spec.id: lr for lr in tl.runtimes[0].layers}
    assert layers["balloon"].rl.aspect == pytest.approx(0.7)
    assert layers["sky"].rl.aspect == pytest.approx(320 / 568)  # a flexible kind with fit 'cover' takes the frame's shape
    assert layers["balloon"].edge_cfg is not None and layers["balloon"].shadow_cfg is not None
    img = render_frame(tl, t=1.0, renderer="cpu")
    assert img.shape == (568, 320, 3)
    sky_top = np.array([int(resolve_palette("day")["sky1"][i : i + 2], 16) for i in (1, 3, 5)])
    assert np.abs(img[4, 20].astype(int) - sky_top).max() < 30  # the sky gradient starts with the palette's sky1
    red, blue = img[..., 0].astype(int), img[..., 2].astype(int)
    assert (red[150:260, 110:210] > blue[150:260, 110:210] + 40).mean() > 0.3  # the balloon's warm panels


def test_flexible_kinds_take_both_sizes_and_fixed_ones_refuse():
    sc = parse_scenario(scenario_with({"id": "h", "art": "hills", "screen_width": 3.0, "screen_height": 0.5}))
    from kolaz.core.schema import layer_aspect

    assert layer_aspect(sc.scenes[0].layers[0], 0.5625) == pytest.approx(6.0)
    issue = issues_of(scenario_with({"id": "b", "art": "balloon", "screen_width": 1.0, "screen_height": 1.0}))[0]
    assert "fixed proportions" in issue.message and issue.path == "/scenes/0/layers/0"


def test_kinds_that_are_not_paper_cutouts_skip_edge_and_shadow():
    layers = [{"id": k, "art": k, "screen_height": 0.5} for k in ("stars", "birds", "tape", "cloud")]
    from kolaz.core import prepare, resolve_times

    tl = prepare(resolve_times(parse_scenario(scenario_with(*layers))))
    cfg = {lr.spec.id: (lr.edge_cfg is not None, lr.shadow_cfg is not None) for lr in tl.runtimes[0].layers}
    assert cfg == {"stars": (False, False), "birds": (False, False), "tape": (False, True), "cloud": (True, True)}


def test_art_errors_point_at_the_parameter_and_suggest_a_fix():
    unknown = issues_of(scenario_with({"id": "a", "art": "baloon", "screen_height": 1}))[0]
    assert unknown.code == "ART_UNKNOWN_KIND" and unknown.path == "/scenes/0/layers/0/art"
    assert "'balloon'" in unknown.hint

    found = {i.path: i for i in issues_of(scenario_with(
        {"id": "a", "art": {"kind": "balloon", "stripez": 3, "colors": ["c9"]}, "screen_height": 1}))}
    assert found["/scenes/0/layers/0/art/stripez"].code == "SCHEMA_UNKNOWN_FIELD"
    assert "'stripes'" in found["/scenes/0/layers/0/art/stripez"].hint
    assert "palette token" in found["/scenes/0/layers/0/art/colors/0"].message

    palette = issues_of(scenario_with({"id": "a", "art": "sun", "screen_height": 1}, style={"palette": "nigth"}))[0]
    assert palette.path == "/style/palette" and "'night'" in palette.hint

    with pytest.raises(ScenarioError) as e:  # the same checks when a spec is rendered on its own
        render("rokcet")
    assert e.value.issues[0].code == "ART_UNKNOWN_KIND" and "'rocket'" in e.value.issues[0].hint
    with pytest.raises(ScenarioError) as e:
        render({"kind": "building", "flors": 3})
    assert "'floors'" in e.value.issues[0].hint


def test_drawing_kind_is_a_small_svg():
    art = {"kind": "drawing", "viewbox": [100, 100], "texture": 0, "jitter": 0, "items": [
        {"path": "M10 10 H90 V90 H10 Z M40 40 H60 V60 H40 Z", "fill": "#FF0000"},  # square with a square hole
        {"circle": [80, 80, 8], "fill": "#0000FF"},
        {"rect": [0, 0, 100, 4], "fill": "#00FF00", "opacity": 0.5},
    ]}
    img = render(art, height=200)
    assert img.shape == (200, 200, 4)
    assert tuple(img[50, 50]) == (255, 0, 0, 255)  # inside the square
    assert img[100, 100, 3] == 0  # the hole
    assert tuple(img[160, 160, :3]) == (0, 0, 255)  # later items are on top
    assert 110 < img[3, 100, 3] < 145  # opacity
    assert img[190, 100, 3] == 0

    curve = parse_path("M0 0 Q50 100 100 0 T200 0 z")
    assert curve[0][1] is True and len(curve[0][0]) > 30
    with pytest.raises(ValueError, match="Arcs are not supported"):
        parse_path("M0 0 A5 5 0 0 1 10 10")
    bad = issues_of(scenario_with({"id": "d", "art": {"kind": "drawing", "items": [{"rect": [0, 0, 5, 5], "circle": [1, 1, 1]}]},
                                   "screen_height": 1}))[0]
    assert "exactly one of" in bad.message and bad.path == "/scenes/0/layers/0/art/items/0"


def test_charts_follow_their_values():
    img = render({"kind": "bars", "values": [1, 4], "gap": 0, "baseline": False, "texture": 0, "jitter": 0}, height=200)
    cols = (img[..., 3] > 128).sum(axis=0)
    left, right = cols[: img.shape[1] // 2].max(), cols[img.shape[1] // 2 :].max()
    assert right / left == pytest.approx(4.0, rel=0.08)
    with pytest.raises(ScenarioError):
        render({"kind": "bars", "values": [0, 0]})


def test_sheet_shows_many_kinds_in_one_picture():
    img = sheet(["balloon", "building", {"kind": "icon", "name": "gear"}], cell=80, columns=3)
    assert img.ndim == 3 and img.shape[2] == 3 and img.shape[1] > 3 * 80


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-m", "kolaz", *args], capture_output=True, text=True, encoding="utf-8")


def test_cli_art_commands(tmp_path):
    listing = json.loads(run_cli("art", "list", "--json").stdout)
    assert set(listing["kinds"]) == set(ART_KINDS) and "night" in listing["palettes"]
    shown = json.loads(run_cli("art", "show", "building", "--json").stdout)
    assert shown["params"]["roof"]["choices"] == ["flat", "pitched", "antenna", "stepped", "tank"]

    out = tmp_path / "tower.png"
    proc = run_cli("art", "render", "building", "--set", "floors=12", "--set", "columns=3", "--set", "roof=tank",
                   "--set", "window_color=#112233", "--height", "300", "-o", str(out), "--json")
    assert proc.returncode == 0, proc.stderr
    info = json.loads(proc.stdout)
    assert info["art"]["floors"] == 12 and info["transparent"]
    with Image.open(out) as im:
        assert im.mode == "RGBA" and im.size == (info["width"], 300)
    proc = run_cli("art", "render", "balloon", "--set", "colors=c3,paper", "--palette", "night", "--preview",
                   "-o", str(tmp_path / "b.png"))
    assert proc.returncode == 0, proc.stderr
    with Image.open(tmp_path / "b.png") as im:
        assert im.mode == "RGB"

    proc = run_cli("art", "sheet", "--kinds", "sun,moon,star", "--cell", "90", "-o", str(tmp_path / "sheet.png"))
    assert proc.returncode == 0 and (tmp_path / "sheet.png").exists()
    proc = run_cli("art", "render", "baloon", "-o", str(tmp_path / "x.png"), "--json")
    assert proc.returncode == 1 and json.loads(proc.stdout)["errors"][0]["code"] == "ART_UNKNOWN_KIND"
