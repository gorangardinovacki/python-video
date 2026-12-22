"""GPU renderer: headless OpenGL 3.3 via ModernGL.

Draws exactly what the CPU renderer draws (same FrameState, same assets, same
blur grid), an order of magnitude faster. Everything is premultiplied linear
RGBA in half-float targets; conversion to sRGB happens once at the end.

Pixel convention: frame pixel y maps to NDC y so that framebuffer row 0 is the
TOP of the picture. Textures are uploaded top row first, so no flips anywhere.
"""
from __future__ import annotations

import math

import numpy as np

from ..assets.prepare import AssetStore
from ..core.dof import blur_downscale
from ..core.state import FrameState, LayerState, ScenePass
from ..core.timeline import Timeline
from .base import GRAIN_GAIN, GRAIN_TILE, VIGNETTE_INNER, VIGNETTE_OUTER, grain_offset, grain_tile, transition_plan
from .color import hex_linear

_VERT_QUAD = """
#version 330
in vec2 in_pos;
uniform vec2 u_center;   // frame px
uniform vec2 u_size;     // frame px
uniform vec2 u_rot;      // cos, sin of the CCW rotation
uniform vec2 u_view;     // frame px spanned by the render target
out vec2 v_uv;
void main() {
    vec2 l = (in_pos - 0.5) * u_size;                       // u right, v down
    vec2 p = u_center + vec2(u_rot.x * l.x + u_rot.y * l.y, -u_rot.y * l.x + u_rot.x * l.y);
    gl_Position = vec4(p / u_view * 2.0 - 1.0, 0.0, 1.0);
    v_uv = in_pos;
}
"""

_FRAG_QUAD = """
#version 330
uniform sampler2D u_tex;
uniform int u_mode;        // 0: premultiplied RGBA, 1: coverage in .r tinted with u_color
uniform float u_opacity;
uniform vec3 u_color;
in vec2 v_uv;
out vec4 f_color;
void main() {
    vec4 t = texture(u_tex, v_uv, -0.5);   // slight negative LOD bias keeps text and edges crisp
    if (u_mode == 0) {
        f_color = t * u_opacity;
    } else {
        float a = t.r * u_opacity;
        f_color = vec4(u_color * a, a);
    }
}
"""

_VERT_FULL = """
#version 330
in vec2 in_pos;
uniform vec2 u_uv_scale;
out vec2 v_uv;
void main() {
    gl_Position = vec4(in_pos * 2.0 - 1.0, 0.0, 1.0);
    v_uv = in_pos * u_uv_scale;
}
"""

_FRAG_BLUR = """
#version 330
uniform sampler2D u_tex;
uniform vec2 u_step;     // one texel along the blur axis, in uv
uniform float u_sigma;   // in texels
in vec2 v_uv;
out vec4 f_color;
void main() {
    int r = int(ceil(3.0 * u_sigma));
    vec4 acc = vec4(0.0);
    float wsum = 0.0;
    for (int i = -r; i <= r; i++) {
        float w = exp(-0.5 * float(i * i) / (u_sigma * u_sigma));
        acc += w * texture(u_tex, v_uv + u_step * float(i));
        wsum += w;
    }
    f_color = acc / wsum;
}
"""

_FRAG_COPY = """
#version 330
uniform sampler2D u_tex;
in vec2 v_uv;
out vec4 f_color;
void main() { f_color = texture(u_tex, v_uv); }
"""

_FRAG_FILL = """
#version 330
uniform vec4 u_fill;
in vec2 v_uv;
out vec4 f_color;
void main() { f_color = u_fill; }
"""

_FRAG_MIX = """
#version 330
uniform sampler2D u_a;
uniform sampler2D u_b;
uniform sampler2D u_mask;   // r: mix towards b, g: band opacity, b: shade
uniform vec2 u_shift_a;     // uv
uniform vec2 u_shift_b;
uniform vec3 u_band;
in vec2 v_uv;
out vec4 f_color;
void main() {
    vec3 a = texture(u_a, v_uv - u_shift_a).rgb;
    vec3 b = texture(u_b, v_uv - u_shift_b).rgb;
    vec3 m = texture(u_mask, v_uv).rgb;
    vec3 c = mix(a, b, m.r) * (1.0 - m.b);
    f_color = vec4(mix(c, u_band, m.g), 1.0);
}
"""

_FRAG_FINAL = """
#version 330
uniform sampler2D u_tex;
uniform sampler2D u_grain;
uniform float u_grain_amount;
uniform vec2 u_grain_offset;
uniform float u_vignette;
uniform vec2 u_size;
in vec2 v_uv;
out vec4 f_color;
void main() {
    vec3 c = texture(u_tex, v_uv).rgb;
    if (u_vignette > 0.0) {
        vec2 q = (gl_FragCoord.xy - u_size * 0.5) / (u_size * 0.5);
        float t = clamp((length(q) / 1.41421356 - %(inner)s) / (%(outer)s - %(inner)s), 0.0, 1.0);
        c *= 1.0 - u_vignette * t * t * (3.0 - 2.0 * t);
    }
    c = clamp(c, 0.0, 1.0);
    vec3 s = mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(vec3(0.0031308), c));
    if (u_grain_amount > 0.0) {
        ivec2 g = ivec2(mod(gl_FragCoord.xy - 0.5 + u_grain_offset, %(tile)s.0));
        s += texelFetch(u_grain, g, 0).r * u_grain_amount;
    }
    f_color = vec4(s, 1.0);
}
""" % {"inner": VIGNETTE_INNER, "outer": VIGNETTE_OUTER, "tile": GRAIN_TILE}


class _Target:
    def __init__(self, ctx, w: int, h: int, dtype: str = "f2"):
        import moderngl

        self.tex = ctx.texture((w, h), 4, dtype=dtype)
        self.tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.tex.repeat_x = self.tex.repeat_y = False
        self.fbo = ctx.framebuffer(color_attachments=[self.tex])
        self.size = (w, h)

    def use(self, ctx) -> None:
        self.fbo.use()
        ctx.viewport = (0, 0, *self.size)

    def release(self) -> None:
        self.fbo.release()
        self.tex.release()


class GlRenderer:
    name = "gl"

    def __init__(self, tl: Timeline, store: AssetStore | None = None):
        import moderngl

        self.mgl = moderngl
        self.ctx = ctx = moderngl.create_context(standalone=True, require=330)
        self.tl = tl
        self.store = store or AssetStore(tl)
        self.W, self.H = W, H = tl.width, tl.height

        self._vbo = ctx.buffer(np.array([0, 0, 1, 0, 0, 1, 1, 1], dtype="f4").tobytes())

        def program(vert: str, frag: str):
            prog = ctx.program(vertex_shader=vert, fragment_shader=frag)
            return prog, ctx.vertex_array(prog, [(self._vbo, "2f", "in_pos")])

        self.p_quad, self.v_quad = program(_VERT_QUAD, _FRAG_QUAD)
        self.p_blur, self.v_blur = program(_VERT_FULL, _FRAG_BLUR)
        self.p_copy, self.v_copy = program(_VERT_FULL, _FRAG_COPY)
        self.p_fill, self.v_fill = program(_VERT_FULL, _FRAG_FILL)
        self.p_mix, self.v_mix = program(_VERT_FULL, _FRAG_MIX)
        self.p_final, self.v_final = program(_VERT_FULL, _FRAG_FINAL)
        for prog in (self.p_blur, self.p_copy, self.p_mix, self.p_final):
            self._set(prog, "u_uv_scale", (1.0, 1.0))
        self._set(self.p_mix, "u_a", 0)
        self._set(self.p_mix, "u_b", 1)
        self._set(self.p_mix, "u_mask", 2)
        self._set(self.p_final, "u_tex", 0)
        self._set(self.p_final, "u_grain", 1)
        self._set(self.p_final, "u_size", (float(W), float(H)))

        self.passes = [_Target(ctx, W, H), _Target(ctx, W, H)]
        self.mixed = _Target(ctx, W, H)
        self.final = _Target(ctx, W, H, dtype="f1")
        self._layer_targets: dict[tuple[int, int], tuple[_Target, _Target]] = {}
        self._textures: dict[str, tuple] = {}
        self._mask = None

        self.grain = ctx.texture((GRAIN_TILE, GRAIN_TILE), 1, grain_tile().astype("f2").tobytes(), dtype="f2")
        self.grain.filter = (moderngl.NEAREST, moderngl.NEAREST)
        ctx.blend_func = (moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA)  # premultiplied "over"

    # ------------------------------------------------------------------ resources

    @staticmethod
    def _set(prog, name: str, value) -> None:
        if name in prog:  # the driver drops uniforms it optimised away
            prog[name].value = value

    def _asset(self, key: str) -> tuple:
        entry = self._textures.get(key)
        if entry is not None:
            return entry
        mgl, ctx = self.mgl, self.ctx
        asset = self.store.get(key)
        if asset.fill_color is not None:
            entry = (None, None, 0.0, 0.0, asset.fill_color)
        else:
            img = asset.rgba[0]
            h, w = img.shape[:2]
            tex = ctx.texture((w, h), 4, img.astype(np.float16).tobytes(), dtype="f2")
            tex.build_mipmaps()
            tex.filter = (mgl.LINEAR_MIPMAP_LINEAR, mgl.LINEAR)
            tex.repeat_x = tex.repeat_y = False
            tex.anisotropy = min(8.0, ctx.max_anisotropy)
            sh = None
            if asset.shadow is not None:
                sh = ctx.texture((w, h), 1, asset.shadow[0].astype(np.float16).tobytes(), dtype="f2")
                sh.build_mipmaps()
                sh.filter = (mgl.LINEAR_MIPMAP_LINEAR, mgl.LINEAR)
                sh.repeat_x = sh.repeat_y = False
            entry = (tex, sh, asset.pad_x, asset.pad_y, None)
        self._textures[key] = entry
        self.store.release(keep=set())  # pixels now live on the GPU
        return entry

    def retain(self, keys: set[str]) -> None:
        """Free textures that are not in `keys` (called when the scene changes)."""
        for key in [k for k in self._textures if k not in keys]:
            tex, sh, *_ = self._textures.pop(key)
            for t in (tex, sh):
                if t is not None:
                    t.release()

    def _blur_targets(self, w: int, h: int) -> tuple[_Target, _Target]:
        pair = self._layer_targets.get((w, h))
        if pair is None:
            pair = self._layer_targets[(w, h)] = (_Target(self.ctx, w, h), _Target(self.ctx, w, h))
        return pair

    def close(self) -> None:
        if self.ctx is None:
            return
        self.retain(set())
        for t in self.passes + [self.mixed, self.final] + [x for pair in self._layer_targets.values() for x in pair]:
            t.release()
        if self._mask is not None:
            self._mask.release()
        self.grain.release()
        self.ctx.release()
        self.ctx = None
        self.store.release()

    # --------------------------------------------------------------------- drawing

    def _quads(self, ls: LayerState, entry: tuple, view: tuple[float, float]) -> None:
        tex, sh_tex, pad_x, pad_y, _ = entry
        prog, strip = self.p_quad, self.mgl.TRIANGLE_STRIP
        sx, sy = 1 + 2 * pad_x, 1 + 2 * pad_y
        a = math.radians(ls.rot_deg)
        prog["u_view"].value = view
        prog["u_rot"].value = (math.cos(a), math.sin(a))
        if ls.shadow is not None and sh_tex is not None:
            sh = ls.shadow
            sh_tex.use(0)
            prog["u_mode"].value = 1
            prog["u_opacity"].value = sh.opacity
            prog["u_color"].value = hex_linear(sh.color)
            prog["u_center"].value = (sh.cx, sh.cy)
            prog["u_size"].value = (sh.w * sx, sh.h * sy)
            self.v_quad.render(strip)
        tex.use(0)
        prog["u_mode"].value = 0
        prog["u_opacity"].value = ls.opacity
        prog["u_center"].value = (ls.cx, ls.cy)
        prog["u_size"].value = (ls.w * sx, ls.h * sy)
        self.v_quad.render(strip)

    def _pass(self, p: ScenePass, target: _Target) -> None:
        ctx, mgl, W, H = self.ctx, self.mgl, self.W, self.H
        strip = mgl.TRIANGLE_STRIP
        target.use(ctx)
        target.fbo.clear(*hex_linear(p.background), 1.0)
        for ls in p.layers:
            entry = self._asset(ls.asset)
            if ls.fill:
                r, g, b = entry[4]
                target.use(ctx)
                ctx.enable(mgl.BLEND)
                self.p_fill["u_fill"].value = (r * ls.opacity, g * ls.opacity, b * ls.opacity, ls.opacity)
                self.v_fill.render(strip)
                continue
            k = blur_downscale(ls.blur_px)
            sigma = ls.blur_px / k
            if sigma < 0.3:
                target.use(ctx)
                ctx.enable(mgl.BLEND)
                self._quads(ls, entry, (float(W), float(H)))
                continue
            # draw the layer alone into a (possibly smaller) buffer, blur it there, then composite
            wk, hk = -(-W // k), -(-H // k)
            a, b = self._blur_targets(wk, hk)
            a.use(ctx)
            a.fbo.clear(0.0, 0.0, 0.0, 0.0)
            ctx.enable(mgl.BLEND)
            self._quads(ls, entry, (float(wk * k), float(hk * k)))
            ctx.disable(mgl.BLEND)
            self.p_blur["u_sigma"].value = sigma
            b.use(ctx)
            a.tex.use(0)
            self.p_blur["u_step"].value = (1.0 / wk, 0.0)
            self.v_blur.render(strip)
            a.use(ctx)
            b.tex.use(0)
            self.p_blur["u_step"].value = (0.0, 1.0 / hk)
            self.v_blur.render(strip)
            target.use(ctx)
            ctx.enable(mgl.BLEND)
            a.tex.use(0)
            self.p_copy["u_uv_scale"].value = (W / (wk * k), H / (hk * k))
            self.v_copy.render(strip)

    def render(self, state: FrameState) -> np.ndarray:
        ctx, mgl, W, H = self.ctx, self.mgl, self.W, self.H
        if (state.width, state.height) != (W, H):
            raise ValueError("FrameState size does not match the renderer")
        strip = mgl.TRIANGLE_STRIP
        for i, p in enumerate(state.passes[:2]):
            self._pass(p, self.passes[i])
        source = self.passes[0]
        ctx.disable(mgl.BLEND)
        if state.transition is not None and len(state.passes) == 2:
            plan = transition_plan(state.transition, W, H)
            mh, mw = plan.mask.shape[:2]
            if self._mask is None or self._mask.size != (mw, mh):
                if self._mask is not None:
                    self._mask.release()
                self._mask = ctx.texture((mw, mh), 3, dtype="f4")
                self._mask.filter = (mgl.NEAREST, mgl.NEAREST)
                self._mask.repeat_x = self._mask.repeat_y = False
            self._mask.write(np.ascontiguousarray(plan.mask, dtype="f4").tobytes())
            self.mixed.use(ctx)
            self.passes[0].tex.use(0)
            self.passes[1].tex.use(1)
            self._mask.use(2)
            self.p_mix["u_shift_a"].value = (plan.shift_a[0] / W, plan.shift_a[1] / H)
            self.p_mix["u_shift_b"].value = (plan.shift_b[0] / W, plan.shift_b[1] / H)
            self.p_mix["u_band"].value = plan.band_color
            self.v_mix.render(strip)
            source = self.mixed

        self.final.use(ctx)
        source.tex.use(0)
        self.grain.use(1)
        gx, gy = grain_offset(state.grain_index)
        self._set(self.p_final, "u_grain_amount", state.grain * GRAIN_GAIN)
        self._set(self.p_final, "u_grain_offset", (float(gx), float(gy)))
        self._set(self.p_final, "u_vignette", state.vignette)
        self.v_final.render(strip)
        data = self.final.fbo.read(components=3, alignment=1)
        return np.frombuffer(data, dtype=np.uint8).reshape(H, W, 3)
