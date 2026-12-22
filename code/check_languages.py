"""Draw the same shader in GLSL, WGSL and Metal, compare the pixels, and compile the HLSL.

uv run --with moderngl --with wgpu --with numpy --with pillow --with compushady --python 3.12 python check_languages.py
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
import wgpu

from glslhost import Host, pixels

HERE, OUT = Path(__file__).parent, Path(__file__).parent / "out"
W, H, T = 320, 180, 1.5


def draw_wgsl(path):
    dev = wgpu.gpu.request_adapter_sync(power_preference="high-performance").request_device_sync()
    mod = dev.create_shader_module(code=path.read_text())
    tex = dev.create_texture(size=(W, H, 1), format="rgba32float",
                             usage=wgpu.TextureUsage.RENDER_ATTACHMENT | wgpu.TextureUsage.COPY_SRC)
    ub = dev.create_buffer_with_data(data=np.array([W, H, T, 0], np.float32), usage=wgpu.BufferUsage.UNIFORM)
    pipe = dev.create_render_pipeline(layout="auto", vertex=dict(module=mod, entry_point="vs"),
                                      fragment=dict(module=mod, entry_point="fs", targets=[dict(format="rgba32float")]))
    bind = dev.create_bind_group(layout=pipe.get_bind_group_layout(0),
                                 entries=[dict(binding=0, resource=dict(buffer=ub))])
    enc = dev.create_command_encoder()
    p = enc.begin_render_pass(color_attachments=[dict(view=tex.create_view(), load_op="clear", store_op="store")])
    p.set_pipeline(pipe); p.set_bind_group(0, bind); p.draw(3); p.end()
    dev.queue.submit([enc.finish()])
    raw = dev.queue.read_texture(dict(texture=tex), dict(bytes_per_row=W * 16, rows_per_image=H), (W, H, 1))
    return np.frombuffer(raw, np.float32).reshape(H, W, 4)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    lang = HERE / "languages"
    glsl = pixels(Host().run(lang / "hello.frag", (W, H), fmt="f4", u_time=T))
    wgsl = draw_wgsl(lang / "hello.wgsl")
    print(f"GLSL vs WGSL:  largest difference {np.abs(glsl - wgsl).max():.1e}")
    if sys.platform == "darwin":
        subprocess.run(["swiftc", "-O", HERE / "metal/hello.swift", "-o", OUT / "hello"], check=True)
        subprocess.run([OUT / "hello", lang / "hello.metal", OUT / "hello.raw", str(W), str(H), str(T)], check=True)
        msl = np.fromfile(OUT / "hello.raw", np.float32).reshape(H, W, 4)[..., :3]
        print(f"GLSL vs Metal: largest difference {np.abs(glsl - msl).max():.1e}")
    from compushady.shaders import hlsl
    hlsl.compile((lang / "hello.hlsl").read_text(), "main", "ps_6_0")
    print("HLSL: compiled with DXC (not drawn)")


if __name__ == "__main__":
    main()
