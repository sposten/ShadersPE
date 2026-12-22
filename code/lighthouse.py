"""Render the lighthouse, any stage, with post-processing and accumulated anti-aliasing.

uv run --with moderngl --with numpy --with pillow python lighthouse.py out.png --stage 6 --size 960 540 --samples 16
"""
import argparse
import time

import numpy as np

from glslhost import HERE, Host, pixels, save


def halton(i, base):
    """The i-th point of a low-discrepancy sequence in [0, 1)."""
    f, r = 1.0, 0.0
    while i:
        f /= base
        r += f * (i % base)
        i //= base
    return r


def render(host, stage=6, size=(960, 540), samples=16, t=2.0, bloom=None):
    total = None
    for i in range(samples):
        jitter = (halton(i + 1, 2) - 0.5, halton(i + 1, 3) - 0.5) if samples > 1 else (0.0, 0.0)
        tex = host.run(HERE / "lighthouse.frag", size, {"STAGE": stage}, "f4",
                       u_time=t, u_jitter=jitter, u_frame=i)
        a = np.frombuffer(tex.read(), np.float32)
        total = a.copy() if total is None else total + a
        tex.release()
    scene = host.ctx.texture(size, 4, (total / samples).astype("f4").tobytes(), dtype="f4")
    scene.repeat_x = scene.repeat_y = False
    half = (size[0] // 2, size[1] // 2)
    b = host.run(HERE / "bright.frag", half, u_source=scene, u_threshold=1.0)
    sigma = half[1] / 45
    for d in ((1.0, 0.0), (0.0, 1.0)):
        b = host.run(HERE / "blur.frag", half, u_source=b, u_direction=d, u_sigma=sigma)
    amount = bloom if bloom is not None else (0.4 if stage >= 6 else 0.0)
    return host.run(HERE / "composite.frag", size, fmt="f1", u_scene=scene, u_bloom=b,
                    u_exposure=1.9, u_bloomAmount=amount,
                    u_vignette=0.4 if stage >= 6 else 0.0)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--stage", type=int, default=6)
    ap.add_argument("--size", type=int, nargs=2, default=(960, 540))
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--time", type=float, default=2.0)
    a = ap.parse_args()
    start = time.perf_counter()
    tex = render(Host(), a.stage, tuple(a.size), a.samples, a.time)
    save(tex, a.out)
    print(f"stage {a.stage}, {a.size[0]}x{a.size[1]}, {a.samples} samples: "
          f"{time.perf_counter() - start:.2f} s, mean {pixels(tex).mean():.3f}")
