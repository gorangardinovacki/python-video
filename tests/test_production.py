"""Production rules (kolaz/production.py): what a scenario can decide, from the manual in docs/PRODUKCIJA.md."""
from __future__ import annotations

import copy
import json
from pathlib import Path

from PIL import Image

from kolaz import production
from kolaz.core.schema import parse_scenario
from kolaz.pipeline import validate

from .conftest import base_scenario


def _scene(sid: str, text: str, src: str = "img/cut.png", bg: str = "img/bg.jpg", art=None) -> dict:
    """A two-depth-plane scene with one subject, one background and one caption."""
    layers = [
        {"id": "bg", "src": bg, "z": 30, "fit": "cover"},
        {"id": "subject", "src": src, "z": 0, "screen_height": 1.0, "pos": [0, 0.2]},
        {"id": "caption", "text": {"content": text, "font": "fonts/Roboto-Bold.ttf"}, "z": -1,
         "screen_height": 0.25, "pos": [0, -0.9]},
    ]
    if art is not None:
        layers[1] = {"id": "subject", "art": art, "z": 0, "screen_height": 1.0, "pos": [0, 0.2]}
    return {"id": sid, "duration": 2, "layers": layers}


def _other_bg(project: Path, name: str = "img/other.jpg") -> str:
    """A second background with different content (same content would count as the same picture)."""
    Image.new("RGB", (320, 240), (200, 60, 40)).save(project / name)
    return name


def _issues(sc, **kw) -> list:
    return production.check(sc, **kw)


def _parse(project: Path, scenes: list[dict]):
    data = base_scenario(scenes=scenes)
    return parse_scenario(data, base_dir=project)


def test_catalogue_is_well_formed():
    ids = [r.id for r in production.RULES]
    assert len(ids) == len(set(ids))
    assert {r.priority for r in production.RULES} == {"MUST", "SHOULD"}
    assert all(r.checked_by for r in production.RULES)
    assert json.loads(json.dumps(production.catalogue()))[0]["id"] == ids[0]


def test_font_rule_needs_every_text_layer_in_the_family(project):
    sc = _parse(project, [_scene("a", "Prvo"), _scene("b", "Drugo")])
    assert [i for i in _issues(sc, font="Roboto") if i.code.startswith("FONT")] == []

    data = base_scenario()
    data["scenes"][0]["layers"][2]["text"] = {"content": "TEST"}  # no font
    issues = _issues(parse_scenario(data, base_dir=project), font="Roboto")
    assert [i.code for i in issues] == ["FONT_NOT_SET"]
    assert issues[0].severity == "error"

    data["scenes"][0]["layers"][2]["text"] = {"content": "TEST", "font": "RobotoMono-Regular.ttf"}
    assert [i.code for i in _issues(parse_scenario(data, base_dir=project), font="Roboto")] == ["FONT_MISMATCH"]

    data["scenes"][0]["layers"][2]["text"] = {"content": "TEST", "font": "Roboto Mono"}
    assert [i.code for i in _issues(parse_scenario(data, base_dir=project), font="Roboto")] == ["FONT_MISMATCH"]

    data["scenes"][0]["layers"][2]["text"] = {"content": "TEST", "font": "assets/fonts/Roboto[wdth,wght].ttf"}
    assert _issues(parse_scenario(data, base_dir=project), font="Roboto") == []


def test_font_rule_is_off_without_a_font(project):
    data = base_scenario()
    data["scenes"][0]["layers"][2]["text"] = {"content": "TEST"}
    assert _issues(parse_scenario(data, base_dir=project)) == []


def test_same_picture_in_neighbours_with_new_text_is_an_error(project):
    sc = _parse(project, [_scene("a", "Prvo"), _scene("b", "Drugo", bg="img/bg.jpg")])
    codes = [i.code for i in _issues(sc)]
    assert codes.count("VARIETY_ADJACENT") == 2  # subject and background both repeat
    assert all(i.severity == "error" for i in _issues(sc) if i.code == "VARIETY_ADJACENT")


def test_same_picture_with_the_same_text_is_allowed(project):
    sc = _parse(project, [_scene("a", "Isto"), _scene("b", "Isto")])
    assert "VARIETY_ADJACENT" not in [i.code for i in _issues(sc)]


def test_different_file_with_the_same_content_counts_as_the_same(project):
    copy_path = project / "img" / "renamed-copy.png"
    copy_path.write_bytes((project / "img" / "cut.png").read_bytes())
    sc = _parse(project, [_scene("a", "Prvo"), _scene("b", "Drugo", src="img/renamed-copy.png")])
    assert "VARIETY_ADJACENT" in [i.code for i in _issues(sc)]


def test_only_neighbours_are_compared(project):
    other = _other_bg(project)
    # a and c share their pictures; b in between does not, so nothing is adjacent-identical
    sc = _parse(project, [_scene("a", "Prvo"), _scene("b", "Drugo", bg=other, art="balloon"),
                          _scene("c", "Treće")])
    assert "VARIETY_ADJACENT" not in [i.code for i in _issues(sc)]


def test_art_specs_are_compared_by_content(project):
    other = _other_bg(project)
    same = _parse(project, [_scene("a", "Prvo", art="balloon"), _scene("b", "Drugo", art="balloon", bg=other)])
    assert "VARIETY_ADJACENT" in [i.code for i in _issues(same)]
    different = _parse(project, [_scene("a", "Prvo", art="balloon"),
                                 _scene("b", "Drugo", art={"kind": "plane"}, bg=other)])
    assert "VARIETY_ADJACENT" not in [i.code for i in _issues(different)]


def test_depth_planes_are_a_warning(project):
    flat = _scene("a", "Prvo")
    for layer in flat["layers"][:2]:
        layer["z"] = 0  # background and subject on one plane
    issues = _issues(_parse(project, [flat]))
    assert [(i.code, i.severity) for i in issues] == [("DEPTH_PLANES", "warning")]


def test_validate_runs_production_rules_only_when_asked(scenario_file):
    assert validate(str(scenario_file))["ok"] is True  # base scenario: no font, no production rules

    result = validate(str(scenario_file), font="Roboto")
    assert result["ok"] is False
    assert any(e["code"] == "FONT_NOT_SET" for e in result["errors"])

    result = validate(str(scenario_file), production=True)
    assert result["ok"] is True  # one scene, no variety problem, two depth planes


def test_validate_keeps_scenario_errors_and_production_issues_together(scenario_file):
    data = copy.deepcopy(json.loads(scenario_file.read_text(encoding="utf-8")))
    data["scenes"][0]["layers"][1]["src"] = "img/missing.png"  # a scenario error
    scenario_file.write_text(json.dumps(data), encoding="utf-8")
    codes = {e["code"] for e in validate(str(scenario_file), font="Roboto")["errors"]}
    assert "ASSET_NOT_FOUND" in codes
    assert "FONT_NOT_SET" in codes
