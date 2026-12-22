"""Compile every shader listing in the guide, exactly as printed.

uv run --with moderngl --with wgpu --with numpy --with pillow --with compushady --python 3.12 python check_listings.py

Listings that are only functions are placed after the code they rely on: common.glsl
and lighthouse.frag for GLSL, or the matching file in wgsl/. Metal is checked by
text against languages/hello.metal, which check_languages.py compiles and draws.
"""
import re
from pathlib import Path

import wgpu

from glslhost import Host, VERT, load

HERE = Path(__file__).parent
GUIDE = HERE.parent / "pro-enough-shaders-guide.md"
GLSL_FN = re.compile(r"^(?:float|vec[234]|uint|int|void|mat[234]) (\w+)\(", re.M)
WGSL_FN = re.compile(r"^(?:@.*\n)*(?:fn (\w+)|struct (\w+))", re.M)
SAME = lambda s: re.sub(r"//.*|\s+", "", s)


def end_of(src, start):
    """Index just past the {...} (and optional semicolon) that begins after start."""
    depth, i = 0, src.index("{", start)
    while True:
        depth += {"{": 1, "}": -1}.get(src[i], 0)
        i += 1
        if depth == 0:
            return i


def glsl(host, block, earlier):
    if "#version" in block:
        full = block.replace("#version 300 es", "#version 410")
        if "gl_Position" in block:
            return host.ctx.program(vertex_shader=full, fragment_shader="#version 410\nout vec4 c;"
                                    "void main() { c = vec4(1.0); }")
        return host.ctx.program(vertex_shader=VERT, fragment_shader=full)
    whole_main = "void main()" in block
    base = load(HERE / "glsl" / ("composite.frag" if whole_main else "lighthouse.frag"))
    base = base[:base.index("void main()")]
    for m in reversed(list(GLSL_FN.finditer(base))):       # swap repeated functions for prototypes
        if re.search(rf"^\w+ {m[1]}\(", block, re.M):
            stop = end_of(base, m.start())
            base = base[:m.start()] + base[m.start():base.index("{", m.start())].rstrip() + ";\n" + base[stop:]
    for m in GLSL_FN.finditer(earlier):                    # helpers printed in earlier listings
        if re.search(rf"\b{m[1]}\(", block) and not re.search(rf"^\w+ {m[1]}\(", base + block, re.M):
            base += "\n" + earlier[m.start():end_of(earlier, m.start())]
    host.ctx.program(vertex_shader=VERT, fragment_shader=base + "\n" + block +
                     ("" if whole_main else "\nvoid main() { fragColor = vec4(1.0); }"))


def wgsl(device, block):
    if "@group" not in block:
        for path in sorted((HERE / "wgsl").glob("*.wgsl")):
            src = path.read_text()
            names = [m[1] or m[2] for m in WGSL_FN.finditer(block)]
            if all(re.search(rf"^(?:fn|struct) {n}\b", src, re.M) for n in names):
                for m in reversed(list(WGSL_FN.finditer(src))):
                    if (m[1] or m[2]) in names:
                        src = src[:m.start()] + src[end_of(src, m.start()):]
                block = src + "\n" + block
                break
        else:
            raise SystemExit("no file matches this WGSL listing:\n" + block)
    device.create_shader_module(code=block)


def main():
    host = Host()
    device = wgpu.gpu.request_adapter_sync(power_preference="high-performance").request_device_sync()
    count, earlier = {}, ""
    text = GUIDE.read_text()
    for m in re.finditer(r"^```(glsl|wgsl|hlsl|metal)\n(.*?)^```", text, re.M | re.S):
        lang, block, line = m[1], m[2], text[:m.start()].count("\n") + 2
        try:
            if lang == "glsl":
                glsl(host, block, earlier)
                if "void main" not in block:
                    earlier += block + "\n"
            elif lang == "wgsl":
                wgsl(device, block)
            elif lang == "hlsl":
                from compushady.shaders import hlsl
                hlsl.compile(block, "main", "ps_6_0")
            else:
                file = SAME((HERE / "languages/hello.metal").read_text())
                assert SAME(block[block.index("fragment"):]) in file, "differs from hello.metal"
            count[lang] = count.get(lang, 0) + 1
        except Exception as err:
            print(f"FAIL {lang} listing at line {line}: {err}")
            count["failed"] = count.get("failed", 0) + 1
    print("listings checked:", count)
    raise SystemExit(1 if "failed" in count else 0)


if __name__ == "__main__":
    main()
