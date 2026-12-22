"""Renderers. `make_renderer("auto", timeline)` picks GL when a GPU context is available, else CPU."""
from __future__ import annotations

from ..core.errors import EnvError, Issue
from ..core.timeline import Timeline
from .base import Renderer


def gl_available() -> tuple[bool, str]:
    """(usable, description or reason)."""
    try:
        import moderngl
    except ImportError:
        return False, "moderngl is not installed (pip install moderngl)"
    try:
        ctx = moderngl.create_context(standalone=True, require=330)
    except Exception as e:  # no driver / no display
        return False, f"could not create an OpenGL 3.3 context: {e}"
    try:
        return True, f"{ctx.info.get('GL_RENDERER')} (OpenGL {ctx.info.get('GL_VERSION')})"
    finally:
        ctx.release()


def make_renderer(kind: str, tl: Timeline) -> Renderer:
    """kind: 'auto' | 'gl' | 'cpu'."""
    if kind not in ("auto", "gl", "cpu"):
        raise ValueError("renderer must be 'auto', 'gl' or 'cpu'")
    if kind in ("auto", "gl"):
        try:
            from .gl import GlRenderer

            return GlRenderer(tl)
        except Exception as e:
            if kind == "gl":
                raise EnvError(Issue(
                    "GL_UNAVAILABLE", f"GL renderer could not start: {e}",
                    hint="Use --renderer cpu, or install moderngl and a GPU driver with OpenGL 3.3.")) from e
    from .cpu import CpuRenderer

    return CpuRenderer(tl)


__all__ = ["Renderer", "gl_available", "make_renderer"]
