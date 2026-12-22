"""Rebuild every figure. Renders come from the real shaders in code/, on the GPU.

uv run --no-project --with numpy --with scipy --with matplotlib --with pillow --with moderngl --with wgpu python figures/make_figures.py
"""
import io
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

FIG = Path(__file__).parent
sys.path.insert(0, str(FIG.parent / "code"))
import check_math as cm
import lighthouse
import wgpuhost
from glslhost import HERE as GLSL, Host, pixels

BLUE, ORANGE, INK, GRAY = "#2563eb", "#ea580c", "#0f172a", "#64748b"
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
                     "font.size": 10, "svg.fonttype": "none", "axes.edgecolor": GRAY, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False})


def svg(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, bbox_inches="tight")
    plt.close(fig)


def photo(fig, name, quality=86):
    buf = io.BytesIO()
    fig.savefig(buf, dpi=220, bbox_inches="tight", pad_inches=0.04, facecolor="white")
    plt.close(fig)
    Image.open(buf).convert("RGB").save(FIG / name, quality=quality, optimize=True)


def panels(images, titles, rows, cols, size, name):
    fig, axes = plt.subplots(rows, cols, figsize=size, squeeze=False)
    for ax, im, title in zip(axes.flat, images, titles):
        ax.imshow(im, interpolation="lanczos")
        ax.set_title(title, fontsize=9.5, loc="left", pad=3)
        ax.axis("off")
    fig.subplots_adjust(wspace=0.03, hspace=0.14)
    photo(fig, name)


def shaping():
    x = np.linspace(0, 1, 500)
    ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    plots = [("step(0.5, x)", (x >= .5) * 1.0), ("smoothstep(0.2, 0.8, x)", ss(.2, .8, x)),
             ("clamp(2x - 0.5, 0, 1)", np.clip(2 * x - .5, 0, 1)), ("fract(3x)", (3 * x) % 1),
             ("0.5 + 0.5 sin(12.57 x)", .5 + .5 * np.sin(4 * np.pi * x)),
             ("exp(-5x) and pow(x, 3)", np.exp(-5 * x))]
    fig, axes = plt.subplots(2, 3, figsize=(6.8, 3.7), sharex=True, sharey=True)
    for ax, (t, y) in zip(axes.flat, plots):
        y = y.copy()
        if "fract" in t or "step(0.5" in t[:9]:
            y[1:][np.abs(np.diff(y)) > .5] = np.nan
        ax.plot(x, y, color=BLUE, lw=2)
        ax.set_title(t, fontsize=9.5, family="monospace")
        ax.set_xticks([0, .5, 1]); ax.set_yticks([0, 1]); ax.set_ylim(-.08, 1.12)
        ax.grid(color="#e2e8f0", lw=.7)
    axes[1, 2].plot(x, x ** 3, color=ORANGE, lw=2, ls="--")
    axes[1, 2].text(.12, .72, "exp", color=BLUE, fontsize=9); axes[1, 2].text(.70, .66, "pow", color=ORANGE, fontsize=9)
    svg(fig, "fig01_shaping.svg")


def buoy(h):
    im = [pixels(h.run(GLSL / "buoy.frag", (840, 600), fmt="f1", u_time=2.0, u_showField=k)) for k in (1, 0)]
    panels(im, ["The distance field, with a ring every 0.1", "The same field, turned into a picture"], 1, 2,
           (6.8, 2.6), "fig02_buoy.jpg")


def noise(h):
    im = pixels(h.run(GLSL / "noise.frag", (1600, 400), fmt="f1"))
    panels([im[:, k * 400 + (8 if k else 0):(k + 1) * 400] for k in range(4)],
           ["Value noise", "Gradient noise", "fBm, 6 octaves", "Warped fBm"], 1, 4, (6.8, 1.9), "fig03_noise.jpg")


def gamma(h):
    im = pixels(h.run(GLSL / "gamma.frag", (1200, 480), fmt="f1"))
    strips = [im[k * 120 + 8:(k + 1) * 120] for k in range(4)]
    panels(strips, ["Blended as sRGB numbers: dull in the middle", "Blended in linear light, then encoded",
                    "A dark ramp with too few levels: bands", "The same few levels, dithered first"],
           4, 1, (6.6, 3.9), "fig04_blend_dither.jpg")


def curves():
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.9, 3.0))
    x = np.logspace(-2.3, 1.3, 400)
    a.plot(x, np.clip(x, 0, 1), color=GRAY, lw=1.6, ls=":")
    a.plot(x, x / (1 + x), color=ORANGE, lw=2, ls="--")
    a.plot(x, np.clip(x * (1 + x / 16) / (1 + x), 0, 1), color=BLUE, lw=2)
    a.set_xscale("log"); a.set_xlabel("scene light (1 = white paper)"); a.set_ylabel("display light")
    a.set_xticks([.01, .1, 1, 10], ["0.01", "0.1", "1", "10"]); a.set_ylim(0, 1.13)
    a.text(.27, .60, "clip", color=GRAY); a.text(5.2, .70, "Reinhard", color=ORANGE)
    a.text(4.4, 1.04, "white at 4", color=BLUE, fontsize=9)
    a.set_title("Tone curves", fontsize=10, loc="left")
    n = np.logspace(-2, 4, 500)
    b.plot(n, cm.pq_encode(n), color=BLUE, lw=2)
    m = n[n <= 1000]
    b.plot(m, cm.hlg_encode((m / 1000) ** (1 / 1.2)), color=ORANGE, lw=2, ls="--")
    b.axvline(203, color=GRAY, lw=1, ls=":")
    b.text(180, .06, "203 nits", color=GRAY, ha="right", fontsize=9)
    b.set_xscale("log"); b.set_xlabel("display light, nits"); b.set_ylabel("signal, 0 to 1")
    b.set_xticks([.01, 1, 100, 10000], ["0.01", "1", "100", "10,000"])
    b.text(2300, .74, "PQ", color=BLUE); b.text(160, .84, "HLG,\n1,000-nit\ndisplay", color=ORANGE, ha="right", va="center", fontsize=9)
    b.set_title("HDR signals", fontsize=10, loc="left")
    svg(fig, "fig05_curves.svg")


def swell(dev):
    t = wgpuhost.Target(dev, 960, 560)
    im = [wgpuhost.swell(dev, t, a, wire=True) for a in (0, 1)]
    panels(im, ["The grid as it was uploaded", "The same grid after the vertex shader"], 1, 2, (6.8, 2.1), "fig06_swell.jpg")


def floor(h):
    n = 256
    y, x = np.mgrid[0:n, 0:n]
    dark = ((x // 32 + y // 32) % 2).astype(bool)
    grout = (x % 32 < 2) | (y % 32 < 2)
    rgb = np.where(dark[..., None], (30, 64, 140), (225, 220, 205))
    rgb = np.where(grout[..., None], (120, 116, 110), rgb).astype(np.uint8)
    tex = h.ctx.texture((n, n), 3, rgb.tobytes())
    tex.build_mipmaps()
    GL = __import__("moderngl")
    out = []
    for filt, aniso in (((GL.NEAREST, GL.NEAREST), 1), ((GL.LINEAR, GL.LINEAR), 1),
                        ((GL.LINEAR_MIPMAP_LINEAR, GL.LINEAR), 1), ((GL.LINEAR_MIPMAP_LINEAR, GL.LINEAR), 16)):
        tex.filter, tex.anisotropy = filt, aniso
        out.append(pixels(h.run(GLSL / "floor.frag", (520, 300), fmt="f1", u_tiles=tex)))
    panels(out, ["Nearest: shimmer and moiré", "Bilinear: smooth up close, still noisy far off",
                 "Trilinear mipmaps: calm, but blurry", "Mipmaps, 16x anisotropic: calm, sharp"],
           2, 2, (6.8, 4.25), "fig07_filtering.jpg")


def brdf():
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.9, 2.9))
    d = np.linspace(0, 90, 300)
    f = lambda f0: f0 + (1 - f0) * (1 - np.cos(np.radians(d))) ** 5
    a.plot(d, f(.04), color=BLUE, lw=2); a.plot(d, f(.02), color=INK, lw=1.6, ls=":")
    a.plot(d, f(.6), color=ORANGE, lw=2, ls="--")
    a.text(6, .09, "plastic 0.04", color=BLUE, fontsize=9); a.text(48, -.005, "water 0.02", color=INK, fontsize=9, va="top")
    a.text(6, .65, "a metal, 0.6", color=ORANGE, fontsize=9)
    a.set_xlabel("angle from straight on, degrees"); a.set_ylabel("fraction reflected")
    a.set_xticks([0, 30, 60, 90]); a.set_ylim(-.09, 1.05); a.set_title("Fresnel (Schlick)", fontsize=10, loc="left")
    t = np.linspace(-60, 60, 600)
    for r, c, ls, tx, ty in ((.3, BLUE, "-", 7, 24), (.5, ORANGE, "--", 14, 4.2), (.8, INK, ":", 36, .5)):
        b.plot(t, cm.d_ggx(np.cos(np.radians(t)), r * r), color=c, ls=ls, lw=2)
        b.text(tx, ty, f"roughness {r}", color=c, fontsize=9)
    b.set_yscale("log"); b.set_ylim(.02, 80); b.set_xlabel("half vector's angle from the normal, degrees")
    b.set_yticks([.1, 1, 10], ["0.1", "1", "10"])
    b.set_ylabel("D, facet density"); b.set_title("GGX distribution", fontsize=10, loc="left")
    svg(fig, "fig08_brdf.svg")


def spheres(h):
    im = pixels(h.run(GLSL / "spheres.frag", (1400, 560), fmt="f1", u_model=1))
    fig, ax = plt.subplots(figsize=(6.8, 2.9))
    ax.imshow(im, interpolation="lanczos")
    ax.set_xticks([140 + 280 * k for k in range(5)], [f"{.08 + .23 * k:.2f}" for k in range(5)])
    ax.set_yticks([140, 420], ["plastic", "metal"]); ax.set_xlabel("roughness"); ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    photo(fig, "fig09_spheres.jpg")


def dock(dev):
    t = wgpuhost.Target(dev, 960, 600)
    k = wgpuhost.Dock(dev)
    near = dict(eye=(-.9, 1.7, 3.6), look=(-1.8, .85, .2), fov=36, light=(-.75, .45, .55))
    panels([k.draw(t, bumps=b, **near) for b in (0, 1)], ["One flat normal per face", "Normals tilted per pixel"],
           1, 2, (6.8, 2.3), "fig10_planks.jpg")
    panels([k.draw(t, bias=0, normal_bias=0, pcf=0), k.draw(t, bias=.03, normal_bias=0, pcf=0),
            k.draw(t, pcf=0), k.draw(t)],
           ["No bias: shadow acne", "Too much bias: shadows detach", "Sensible bias, one tap: jagged edges",
            "Sensible bias, 5x5 PCF: soft edges"], 2, 2, (6.8, 4.5), "fig11_shadows.jpg")


def march(h):
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.9, 2.75), gridspec_kw=dict(width_ratios=[1, 1.12]))
    circles = [((3.3, 2.35), .85), ((6.3, 1.0), .95)]
    dist = lambda p: min(np.hypot(p[0] - c[0], p[1] - c[1]) - r for c, r in circles)
    for (c, r) in circles:
        a.add_patch(plt.Circle(c, r, fc="#cbd5e1", ec=INK, lw=1.2, hatch="//"))
    p, dr = np.array([0.0, .9]), np.array([1, .03]) / np.hypot(1, .03)
    n = 0
    while dist(p) > .02 and n < 40:
        d = dist(p)
        a.add_patch(plt.Circle(p, d, fc="none", ec=BLUE, lw=1))
        a.plot(*p, "o", color=ORANGE, ms=4, zorder=5)
        p = p + dr * d; n += 1
    a.plot(*p, "o", color=ORANGE, ms=4, zorder=5)
    a.plot([0, p[0]], [.9, p[1]], color=ORANGE, lw=1.2)
    a.text(-.05, -.2, "eye", fontsize=9, ha="center"); a.set_xlim(-1.6, 7.4); a.set_ylim(-1.0, 3.5)
    a.set_aspect("equal"); a.axis("off"); a.set_title(f"Each step is as long as it's safe ({n} steps)", fontsize=9.5, loc="left")
    tex = h.run(GLSL / "lighthouse.frag", (960, 540), {"STAGE": 1, "SHOW_STEPS": 1}, "f4", u_time=2.0)
    m = b.imshow(pixels(tex)[..., 0], cmap="cividis", vmin=0, vmax=80); b.axis("off")
    b.set_title("Steps per pixel in the lighthouse scene", fontsize=9.5, loc="left")
    cb = fig.colorbar(m, ax=b, fraction=.028, pad=.02, ticks=[0, 40, 80]); cb.ax.set_yticklabels(["0", "40", "80+"])
    cb.outline.set_visible(False)
    photo(fig, "fig12_march.jpg", 90)


def stages(h):
    im = [pixels(lighthouse.render(h, s, (800, 450), 16)) for s in range(1, 7)]
    panels(im, ["1. Hit or miss", "2. Normals", "3. Materials and shadows", "4. Sky and sea", "5. Fog and the beam",
                "6. Bloom and vignette"], 3, 2, (6.8, 6.1), "fig13_stages.jpg")
    im = pixels(lighthouse.render(h, 6, (1600, 900), 64))
    Image.fromarray((im * 255 + .5).astype(np.uint8)).save(FIG / "fig14_lighthouse.jpg", quality=88, optimize=True)


def current(dev):
    wgpuhost.current(dev, (1440, 600), 300_000).save(FIG / "fig15_current.jpg", quality=84, optimize=True)


if __name__ == "__main__":
    h, dev = Host(), wgpuhost.device()
    shaping(); buoy(h); noise(h); gamma(h); curves(); swell(dev); floor(h); brdf()
    spheres(h); dock(dev); march(h); stages(h); current(dev)
    for f in sorted(FIG.glob("fig*")):
        print(f"{f.name}: {f.stat().st_size / 1024:.0f} KB")
