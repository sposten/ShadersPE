# ShadersPE — The "Pro Enough" Guide to Shaders & Real-Time Graphics

A friendly, practical, zero-gatekeeping guide to writing shaders: drawing with math, color and HDR done right, physically based light, shadows, and one complete project, a lighthouse at dusk in fog, built from a blank file.

## Files in This Repository

- **[`pro-enough-shaders-guide.md`](pro-enough-shaders-guide.md)** — Full Markdown source (with Mermaid diagrams, math, tables, and exercises).
- **[`pro-enough-shaders-guide.html`](pro-enough-shaders-guide.html)** — Standalone, offline, print-ready HTML handout.
- **[`pro-enough-shaders-guide.pdf`](pro-enough-shaders-guide.pdf)** — Ready-to-share PDF version.
- **[`figures/`](figures/)** — 15 figures and `make_figures.py`, which renders them with the guide's own shaders.
- **[`code/`](code/)** — Every shader in GLSL, WGSL, HLSL and Metal, a small browser viewer, and the scripts that compile and check the listings.

## What's Inside

1. **Part 1: Foundations** — What a shader is, a 90-second history, setup, the pipeline, four languages compared, coordinates, and shaping functions.
2. **Part 2: Drawing With Math** — Signed distance fields, anti-aliasing, noise, linear light and sRGB, tone mapping, HDR output, and dithering.
3. **Part 3: Surfaces and Light** — Vertex shaders, textures, Blinn-Phong, physically based rendering, normal mapping, image-based lighting, shadow maps, and transparency.
4. **Part 4: The Gull Point Lighthouse** — A running project in six stages: ray marching, modeling, materials, sky and sea, fog and a light beam, bloom, and anti-aliasing.
5. **Part 5: The Working World** — Post-processing, compute shaders, renderer designs, ray tracing and upscaling in outline, precision, speed, debugging tools, flash safety, and a "My screen is black, now what?" playbook.
6. **Appendix A:** Cheat Sheet (four-language lookup, coordinates, shapes, color, light).
7. **Appendix B:** A–Z Glossary.
8. **Appendix C:** Where to Learn More.
9. **Appendix D:** Answers to the Try It Yourself Problems.

## Run the Shaders

```bash
cd code
python3 -m http.server 8000
```

Then open `http://localhost:8000/viewer/`. See [`code/README.md`](code/README.md) for the rest.

## Build

```bash
~/Claude/pe-guides-kit/.venv/bin/python ~/Claude/pe-guides-kit/build_guide.py pro-enough-shaders-guide.md
```

Regenerate the figures with `uv run --no-project --with numpy --with scipy --with matplotlib --with pillow --with moderngl --with wgpu python figures/make_figures.py`.

## Read It Online

The latest edition of every guide in the series is at **[proenough.com/guides](https://proenough.com/guides/)**.

## Suggest a Change

Corrections and improvements are welcome. [Open an issue](../../issues/new/choose) to flag a mistake, or send a pull request that edits `pro-enough-shaders-guide.md` (the HTML and PDF are rebuilt after merging). See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the details.

## License

© 2026 Sam Posten, ProEnough LLC. Licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (see [`LICENSE`](LICENSE)). You're free to read, print, share, and adapt it, including for classes and workshops, as long as you credit "Sam Posten, ProEnough LLC (proenough.com)" and share adapted versions under the same license.
