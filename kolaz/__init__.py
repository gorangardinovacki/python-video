"""kolaz: 2.5D collage explainer videos from still images and audio.

Library first. The CLI (`kolaz ...`) and MCP server are thin wrappers over the
functions exported here; every stage can be used on its own.

    from kolaz import load_scenario, resolve, evaluate, render_frame, render_video
    from kolaz.art import render, sheet          # built-in illustrations, usable without a scenario
"""
from .core.errors import EnvError, Issue, KolazError, ScenarioError
from .core.evaluate import evaluate
from .core.schema import Scenario, json_schema, load_scenario, parse_scenario
from .core.state import FrameState
from .core.timeline import Timeline
from .pipeline import inspect, render_frame, render_sheet, render_video, resolve, save_image, validate

__version__ = "0.1.0"

__all__ = [
    "EnvError", "FrameState", "Issue", "KolazError", "Scenario", "ScenarioError", "Timeline",
    "evaluate", "inspect", "json_schema", "load_scenario", "parse_scenario", "render_frame", "render_sheet",
    "render_video", "resolve", "save_image", "validate", "__version__",
]
