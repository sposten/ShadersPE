# Code for the Shaders Guide

All of it was written for this guide. CC BY-SA 4.0, like the text.

| Path | What it is |
| :--- | :--- |
| `viewer/index.html` | WebGL 2 viewer. Run `python3 -m http.server 8000` here, then open `http://localhost:8000/viewer/` |
| `viewer/current.html` | WebGPU particles, live |
| `glsl/lighthouse.frag` | Gull Point, stages 1 to 6 (Part 4) |
| `glsl/common.glsl` | Noise, color, distance and PBR functions shared by the rest |
| `glsl/bright.frag`, `blur.frag`, `composite.frag` | The finishing passes (Section 29) |
| `glsl/hello.frag`, `buoy.frag`, `noise.frag`, `gamma.frag`, `spheres.frag`, `floor.frag` | Small shaders from Parts 1 to 3 |
| `wgsl/dock.wgsl`, `swell.wgsl`, `current.wgsl` | Shadows and normal mapping, vertex waves, compute particles |
| `languages/` | The same shader in GLSL, WGSL, HLSL and Metal |
| `metal/` | Offscreen Metal host, and an HDR (EDR) view that is type-checked but untested on a display |
| `glslhost.py`, `lighthouse.py`, `wgpuhost.py` | Render to image files |
| `check_listings.py` | Compiles every shader listing printed in the guide |
| `check_languages.py` | Draws three of the four languages and compares the pixels; compiles the HLSL |
| `check_math.py` | Recomputes the numbers in the text |
| `bench.py` | GPU time per lighthouse stage |

Run the scripts from this folder with [uv](https://docs.astral.sh/uv/):

```bash
uv run --with moderngl --with numpy --with pillow python lighthouse.py gull.png --stage 6
uv run --with moderngl --with wgpu --with numpy --with pillow python wgpuhost.py out
uv run --with moderngl --with wgpu --with numpy --with pillow --with compushady --python 3.12 python check_listings.py
```

Tested on one Mac (Apple M5 Max, macOS 27) and in headless Chromium. Not tested on Windows, Linux, phones, Safari or Firefox.
