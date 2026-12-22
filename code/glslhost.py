"""Run the guide's GLSL ES 3.00 fragment shaders offscreen with ModernGL.

uv run --with moderngl --with numpy --with pillow python glslhost.py glsl/hello.frag out.png
"""
import re
import sys
from pathlib import Path

import moderngl
import numpy as np
from PIL import Image

HERE = Path(__file__).parent / "glsl"
VERT = """#version 410
void main() {                       // one triangle that covers the screen
    vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
    gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
}"""


def load(path, defines=None):
    """Read a shader, paste #include files, add #defines, retarget to desktop GL."""
    src = Path(path).read_text()
    src = re.sub(r'#include "([^"]+)"', lambda m: (HERE / m[1]).read_text(), src)
    extra = "".join(f"#define {k} {v}\n" for k, v in (defines or {}).items())
    return src.replace("#version 300 es\n", "#version 410\n" + extra, 1)


class Host:
    def __init__(self):
        self.ctx = moderngl.create_standalone_context()
        self.vao = {}

    def program(self, path, defines=None):
        key = (str(path), tuple(sorted((defines or {}).items())))
        if key not in self.vao:
            prog = self.ctx.program(vertex_shader=VERT, fragment_shader=load(path, defines))
            self.vao[key] = self.ctx.vertex_array(prog, [])
        return self.vao[key]

    def run(self, path, size, defines=None, fmt="f2", **uniforms):
        """Draw one full-screen pass. Returns a texture (keep it or read it)."""
        vao = self.program(path, defines)
        tex = self.ctx.texture(size, 4, dtype=fmt)
        tex.repeat_x = tex.repeat_y = False
        fbo = self.ctx.framebuffer([tex])
        fbo.use()
        uniforms.setdefault("u_resolution", size)
        unit = 0
        for name, value in uniforms.items():
            if name not in vao.program:
                continue                       # the compiler dropped an unused uniform
            if isinstance(value, moderngl.Texture):
                value.use(unit)
                vao.program[name] = unit
                unit += 1
            else:
                vao.program[name] = value
        vao.render(moderngl.TRIANGLES, vertices=3)
        fbo.release()
        return tex


def pixels(tex):
    """Texture to a float array, top row first, RGB."""
    dt = {"f1": np.uint8, "f2": np.float16, "f4": np.float32}[tex.dtype]
    a = np.frombuffer(tex.read(), dt).reshape(tex.height, tex.width, 4)[::-1, :, :3]
    return a / 255.0 if dt is np.uint8 else a.astype(np.float32)


def save(tex, path):
    a = np.clip(pixels(tex), 0, 1)
    Image.fromarray((a * 255 + 0.5).astype(np.uint8)).save(path)


if __name__ == "__main__":
    frag, out = sys.argv[1], sys.argv[2]
    size = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (960, 540)
    host = Host()
    save(host.run(frag, size, fmt="f1", u_time=2.0), out)
    print("wrote", out)
