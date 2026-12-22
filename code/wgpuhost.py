"""Raster demos in WGSL, run natively through wgpu-py: shadows, normal detail, a vertex-shader sea.

uv run --with wgpu --with numpy --with pillow python wgpuhost.py outdir
"""
import sys
from pathlib import Path

import numpy as np
import wgpu
from PIL import Image

HERE = Path(__file__).parent / "wgsl"
COLOR, DEPTH = "rgba8unorm-srgb", "depth32float"


def device():
    adapter = wgpu.gpu.request_adapter_sync(power_preference="high-performance")
    return adapter.request_device_sync()


# ---------- Matrices: column vectors, right-handed, depth 0..1 (WebGPU, Metal, D3D) ----------

def normalize(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def look_at(eye, target, up=(0, 1, 0)):
    f = normalize(np.subtract(target, eye))
    r = normalize(np.cross(f, up))
    u = np.cross(r, f)
    m = np.eye(4)
    m[0, :3], m[1, :3], m[2, :3] = r, u, -f
    m[:3, 3] = -m[:3, :3] @ np.asarray(eye, float)
    return m


def perspective(fov_y_deg, aspect, near, far):
    s = 1 / np.tan(np.radians(fov_y_deg) / 2)
    m = np.zeros((4, 4))
    m[0, 0], m[1, 1] = s / aspect, s
    m[2, 2], m[2, 3] = far / (near - far), near * far / (near - far)
    m[3, 2] = -1
    return m


def ortho(half, near, far):
    m = np.eye(4)
    m[0, 0] = m[1, 1] = 1 / half
    m[2, 2], m[2, 3] = 1 / (near - far), near / (near - far)
    return m


def place(x, y, z, scale=1.0, turn=0.0):
    c, s = np.cos(turn) * scale, np.sin(turn) * scale
    return np.array([[c, 0, s, x], [0, scale, 0, y], [-s, 0, c, z], [0, 0, 0, 1.0]])


def columns(m):
    """WGSL stores matrices column by column, so transpose before copying."""
    return np.asarray(m, np.float32).T.ravel()


# ---------- Meshes: position, normal, uv ----------

def box():
    v, idx = [], []
    for axis in range(3):
        for side in (-1, 1):
            n = np.zeros(3); n[axis] = side
            u = np.roll([1.0, 0, 0], axis + 1); w = np.cross(n, u)
            b = len(v)
            for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                v.append([*(n + a * u + c * w), *n, a / 2 + 0.5, c / 2 + 0.5])
            idx += [b, b + 1, b + 2, b, b + 2, b + 3]
    return np.array(v, np.float32), np.array(idx, np.uint32)


def sphere(rows=32, cols=64):
    v, idx = [], []
    for i in range(rows + 1):
        for j in range(cols + 1):
            a, b = np.pi * i / rows, 2 * np.pi * j / cols
            n = [np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)]
            v.append([*n, *n, j / cols, i / rows])
    for i in range(rows):
        for j in range(cols):
            a, b = i * (cols + 1) + j, (i + 1) * (cols + 1) + j
            idx += [a, a + 1, b, a + 1, b + 1, b]
    return np.array(v, np.float32), np.array(idx, np.uint32)


class Target:
    """An offscreen color + depth pair with 4x MSAA, readable as an image."""

    def __init__(self, dev, w, h):
        self.dev, self.w, self.h = dev, w, h
        tex = lambda fmt, n, use: dev.create_texture(size=(w, h, 1), format=fmt, sample_count=n, usage=use)
        ra = wgpu.TextureUsage.RENDER_ATTACHMENT
        self.msaa, self.depth = tex(COLOR, 4, ra), tex(DEPTH, 4, ra)
        self.out = tex(COLOR, 1, ra | wgpu.TextureUsage.COPY_SRC)

    def begin(self, enc, clear):
        return enc.begin_render_pass(
            color_attachments=[dict(view=self.msaa.create_view(), resolve_target=self.out.create_view(),
                                    clear_value=(*clear, 1), load_op="clear", store_op="discard")],
            depth_stencil_attachment=dict(view=self.depth.create_view(), depth_clear_value=1.0,
                                          depth_load_op="clear", depth_store_op="discard"))

    def image(self):
        raw = self.dev.queue.read_texture(dict(texture=self.out), dict(bytes_per_row=self.w * 4, rows_per_image=self.h),
                                          (self.w, self.h, 1))
        return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(self.h, self.w, 4)[..., :3])


VERTEX = [dict(array_stride=32, step_mode="vertex", attributes=[
    dict(format="float32x3", offset=0, shader_location=0),
    dict(format="float32x3", offset=12, shader_location=1),
    dict(format="float32x2", offset=24, shader_location=2)])]


class Dock:
    def __init__(self, dev, shadow_size=1024):
        self.dev = dev
        mod = dev.create_shader_module(code=(HERE / "dock.wgsl").read_text())
        buf = lambda a, use: dev.create_buffer_with_data(data=a, usage=use)
        wood, steel, orange, white = (0.36, 0.20, 0.09), (0.62, 0.65, 0.70), (0.85, 0.22, 0.02), (0.8, 0.8, 0.78)
        boxes = [(place(0, -10, 0, 10), wood, 0, .75, 0), (place(-1.9, .8, .2, .8, .35), wood, 0, .7, 1),
                 (place(-1.7, 2.1, .1, .5, -.2), wood, 0, .7, 1), (place(2.3, .6, -1.6, .6, .8), wood, 0, .7, 1)]
        balls = [(place(.5, .7, 1.0, .7), orange, 0, .35, 0), (place(1.9, .5, .9, .5), steel, 1, .28, 0),
                 (place(-.3, .4, 2.3, .4), white, 0, .6, 0)]
        self.meshes = []
        for (v, i), n, first in ((box(), len(boxes), 0), (sphere(), len(balls), len(boxes))):
            self.meshes.append((buf(v, wgpu.BufferUsage.VERTEX), buf(i, wgpu.BufferUsage.INDEX), len(i), n, first))
        rows = [np.concatenate([columns(m), [*c, 1], [me, ro, pat, 0]]).astype(np.float32)
                for m, c, me, ro, pat in boxes + balls]
        self.objects = buf(np.array(rows), wgpu.BufferUsage.STORAGE)
        self.frame = dev.create_buffer(size=192, usage=wgpu.BufferUsage.UNIFORM | wgpu.BufferUsage.COPY_DST)
        self.shadow = dev.create_texture(size=(shadow_size, shadow_size, 1), format=DEPTH,
                                         usage=wgpu.TextureUsage.RENDER_ATTACHMENT | wgpu.TextureUsage.TEXTURE_BINDING)
        VF = wgpu.ShaderStage.VERTEX | wgpu.ShaderStage.FRAGMENT
        g0 = dev.create_bind_group_layout(entries=[
            dict(binding=0, visibility=VF, buffer=dict(type="uniform")),
            dict(binding=1, visibility=VF, buffer=dict(type="read-only-storage"))])
        g1 = dev.create_bind_group_layout(entries=[
            dict(binding=0, visibility=wgpu.ShaderStage.FRAGMENT, texture=dict(sample_type="depth")),
            dict(binding=1, visibility=wgpu.ShaderStage.FRAGMENT, sampler=dict(type="comparison"))])
        self.bind0 = dev.create_bind_group(layout=g0, entries=[
            dict(binding=0, resource=dict(buffer=self.frame)), dict(binding=1, resource=dict(buffer=self.objects))])
        self.bind1 = dev.create_bind_group(layout=g1, entries=[
            dict(binding=0, resource=self.shadow.create_view()),
            dict(binding=1, resource=dev.create_sampler(compare="less-equal", mag_filter="linear", min_filter="linear"))])
        depth = dict(format=DEPTH, depth_write_enabled=True, depth_compare="less")
        self.p_shadow = dev.create_render_pipeline(
            layout=dev.create_pipeline_layout(bind_group_layouts=[g0]),
            vertex=dict(module=mod, entry_point="vs_shadow", buffers=VERTEX), depth_stencil=depth,
            primitive=dict(topology="triangle-list", cull_mode="none"))
        self.p_main = dev.create_render_pipeline(
            layout=dev.create_pipeline_layout(bind_group_layouts=[g0, g1]),
            vertex=dict(module=mod, entry_point="vs_main", buffers=VERTEX), depth_stencil=depth,
            fragment=dict(module=mod, entry_point="fs_main", targets=[dict(format=COLOR)]),
            primitive=dict(topology="triangle-list", cull_mode="back"), multisample=dict(count=4))

    def draw(self, target, eye=(3.2, 3.6, 7.5), look=(0, .7, .2), fov=36, light=(-.62, .62, .48),
             bias=0.0005, normal_bias=0.05, pcf=2.0, bumps=1.0):
        l = normalize(light)
        vp = perspective(fov, target.w / target.h, .1, 60) @ look_at(eye, look)
        lvp = ortho(6.0, 1, 30) @ look_at(l * 15, (0, 0, 0))
        data = np.concatenate([columns(vp), columns(lvp), [*eye, bias], [*l, normal_bias],
                               [1.5, 1.32, 1.08, pcf], [bumps, 0, 0, 0]]).astype(np.float32)
        self.dev.queue.write_buffer(self.frame, 0, data)
        enc = self.dev.create_command_encoder()
        p = enc.begin_render_pass(color_attachments=[], depth_stencil_attachment=dict(
            view=self.shadow.create_view(), depth_clear_value=1.0, depth_load_op="clear", depth_store_op="store"))
        self._meshes(p, self.p_shadow, False)
        p = target.begin(enc, (.45, .52, .62))
        self._meshes(p, self.p_main, True)
        self.dev.queue.submit([enc.finish()])
        return target.image()

    def _meshes(self, p, pipeline, lit):
        p.set_pipeline(pipeline)
        p.set_bind_group(0, self.bind0)
        if lit:
            p.set_bind_group(1, self.bind1)
        for vb, ib, count, n, first in self.meshes:
            p.set_vertex_buffer(0, vb)
            p.set_index_buffer(ib, "uint32")
            p.draw_indexed(count, n, 0, 0, first)
        p.end()


def swell(dev, target, amount=1.0, wire=False, cells=60, half=15.0, t=1.0):
    mod = dev.create_shader_module(code=(HERE / "swell.wgsl").read_text())
    g = np.linspace(-half, half, cells + 1, dtype=np.float32)
    v = np.array([(x, z) for z in g for x in g], np.float32)
    i = np.arange(cells * (cells + 1)).reshape(cells, cells + 1)[:, :-1].ravel()
    w = cells + 1
    quads = np.stack([i, i + w, i + 1, i + 1, i + w, i + w + 1], 1).ravel().astype(np.uint32)
    lines = np.stack([i, i + 1, i, i + w], 1).ravel().astype(np.uint32)
    eye = np.array([0, 6.5, 19.0])
    vp = perspective(35, target.w / target.h, .1, 100) @ look_at(eye, (0, -.8, 0))
    data = np.concatenate([columns(vp), [*eye, t], [amount, 0, 0, 0]]).astype(np.float32)
    ub = dev.create_buffer_with_data(data=data, usage=wgpu.BufferUsage.UNIFORM)
    vb = dev.create_buffer_with_data(data=v, usage=wgpu.BufferUsage.VERTEX)
    enc = dev.create_command_encoder()
    p = target.begin(enc, (.85, .88, .92))
    for idx, topo, entry in ((quads, "triangle-list", "fs_main"), (lines, "line-list", "fs_wire"))[: 2 if wire else 1]:
        pipe = dev.create_render_pipeline(
            layout="auto", vertex=dict(module=mod, entry_point="vs_main", buffers=[
                dict(array_stride=8, step_mode="vertex", attributes=[dict(format="float32x2", offset=0, shader_location=0)])]),
            fragment=dict(module=mod, entry_point=entry, targets=[dict(format=COLOR)]),
            depth_stencil=dict(format=DEPTH, depth_write_enabled=True, depth_compare="less-equal",
                               depth_bias=4 if entry == "fs_main" else 0,       # push triangles behind the lines
                               depth_bias_slope_scale=2.0 if entry == "fs_main" else 0.0),
            primitive=dict(topology=topo), multisample=dict(count=4))
        ib = dev.create_buffer_with_data(data=idx, usage=wgpu.BufferUsage.INDEX)
        p.set_pipeline(pipe)
        p.set_bind_group(0, dev.create_bind_group(layout=pipe.get_bind_group_layout(0),
                                                  entries=[dict(binding=0, resource=dict(buffer=ub))]))
        p.set_vertex_buffer(0, vb)
        p.set_index_buffer(ib, "uint32")
        p.draw_indexed(len(idx))
    p.end()
    dev.queue.submit([enc.finish()])
    return target.image()


def current(dev, size=(960, 480), count=200_000, steps=150):
    """Compute-shader particles: move, count per pixel, then show the counts."""
    mod = dev.create_shader_module(code=(HERE / "current.wgsl").read_text())
    w, h = size
    B = wgpu.BufferUsage
    params = np.zeros(8, np.uint32)
    params[:3] = w, h, count
    ub = dev.create_buffer(size=32, usage=B.UNIFORM | B.COPY_DST)
    parts = dev.create_buffer(size=count * 16, usage=B.STORAGE)
    cells = dev.create_buffer(size=w * h * 4, usage=B.STORAGE)
    entries = [dict(binding=i, resource=dict(buffer=b)) for i, b in enumerate((ub, parts, cells))]
    groups = {"cs_start": count // 64 + 1, "cs_clear": w * h // 64 + 1, "cs_move": count // 64 + 1}
    ro = lambda k: dict(type=k)
    layout = dev.create_bind_group_layout(entries=[
        dict(binding=i, visibility=wgpu.ShaderStage.COMPUTE, buffer=ro(k))
        for i, k in enumerate(("uniform", "storage", "storage"))])
    pl = dev.create_pipeline_layout(bind_group_layouts=[layout])
    pipes = {k: dev.create_compute_pipeline(layout=pl, compute=dict(module=mod, entry_point=k)) for k in groups}
    bind = dev.create_bind_group(layout=layout, entries=entries)
    for s in range(steps):
        params[3] = s
        params[4:7] = np.array([s / 60, 1 / 60, 1.0], np.float32).view(np.uint32)
        dev.queue.write_buffer(ub, 0, params)
        enc = dev.create_command_encoder()
        p = enc.begin_compute_pass()
        p.set_bind_group(0, bind)
        for name in (["cs_start"] if s == 0 else []) + (["cs_clear"] if s % 40 == 0 else []) + ["cs_move"]:
            p.set_pipeline(pipes[name])
            p.dispatch_workgroups(groups[name])
        p.end()
        dev.queue.submit([enc.finish()])
    out = dev.create_texture(size=(w, h, 1), format=COLOR,
                             usage=wgpu.TextureUsage.RENDER_ATTACHMENT | wgpu.TextureUsage.COPY_SRC)
    show = dev.create_render_pipeline(layout="auto", vertex=dict(module=mod, entry_point="vs_full"),
                                      fragment=dict(module=mod, entry_point="fs_show", targets=[dict(format=COLOR)]))
    enc = dev.create_command_encoder()
    p = enc.begin_render_pass(color_attachments=[dict(view=out.create_view(), load_op="clear", store_op="store")])
    p.set_pipeline(show)
    p.set_bind_group(0, dev.create_bind_group(layout=show.get_bind_group_layout(0), entries=[
        dict(binding=0, resource=dict(buffer=ub)), dict(binding=3, resource=dict(buffer=cells))]))
    p.draw(3)
    p.end()
    dev.queue.submit([enc.finish()])
    raw = dev.queue.read_texture(dict(texture=out), dict(bytes_per_row=w * 4, rows_per_image=h), (w, h, 1))
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(h, w, 4)[..., :3])


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
    out.mkdir(parents=True, exist_ok=True)
    dev = device()
    target = Target(dev, 800, 512)
    dock = Dock(dev)
    dock.draw(target).save(out / "dock.png")
    dock.draw(target, bias=0, normal_bias=0, pcf=0).save(out / "shadow_acne.png")
    dock.draw(target, bias=0.03, normal_bias=0, pcf=0).save(out / "shadow_peter_pan.png")
    dock.draw(target, pcf=0).save(out / "shadow_hard.png")
    near = dict(eye=(-.9, 1.7, 3.6), look=(-1.8, .85, .2), fov=36, light=(-.75, .45, .55))
    dock.draw(target, bumps=0, **near).save(out / "bumps_off.png")
    dock.draw(target, bumps=1, **near).save(out / "bumps_on.png")
    swell(dev, target, 0.0, wire=True).save(out / "swell_flat.png")
    swell(dev, target, 1.0, wire=True).save(out / "swell_up.png")
    current(dev).save(out / "current.png")
    print("wrote", *sorted(p.name for p in out.glob("*.png")))
