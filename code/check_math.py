"""Check the numbers and formulas the guide relies on. Pure NumPy, no GPU.

uv run --with numpy --with scipy python check_math.py
"""
import numpy as np
from scipy import integrate

PI = np.pi


# ---------- Transfer functions ----------
def srgb_to_linear(c):
    c = np.asarray(c, float)
    return np.where(c < 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(c):
    c = np.asarray(c, float)
    return np.where(c < 0.0031308, 12.92 * c, 1.055 * np.maximum(c, 1e-12) ** (1 / 2.4) - 0.055)


M1, M2 = 2610 / 16384, 2523 / 4096 * 128
C1, C2, C3 = 3424 / 4096, 2413 / 4096 * 32, 2392 / 4096 * 32


def pq_encode(nits):
    y = (np.asarray(nits, float) / 10000) ** M1
    return ((C1 + C2 * y) / (1 + C3 * y)) ** M2


def pq_decode(e):
    p = np.asarray(e, float) ** (1 / M2)
    return 10000 * (np.maximum(p - C1, 0) / (C2 - C3 * p)) ** (1 / M1)


HA = 0.17883277
HB, HC = 1 - 4 * HA, 0.5 - HA * np.log(4 * HA)


def hlg_encode(e):
    e = np.asarray(e, float)
    return np.where(e <= 1 / 12, np.sqrt(3 * e), HA * np.log(np.maximum(12 * e - HB, 1e-9)) + HC)


# ---------- PBR ----------
def d_ggx(nh, a):
    d = nh * nh * (a * a - 1) + 1
    return a * a / (PI * d * d)


def v_smith(nv, nl, a):
    a2 = a * a
    return 0.5 / (nl * np.sqrt(nv * nv * (1 - a2) + a2) + nv * np.sqrt(nl * nl * (1 - a2) + a2))


def ggx_is_normalized(a):
    """Projected microfacet area must be exactly 1."""
    f = lambda th: d_ggx(np.cos(th), a) * np.cos(th) * np.sin(th) * 2 * PI
    return integrate.quad(f, 0, PI / 2, limit=400, points=[min(a, 1.5)])[0]


def furnace(rough, nv, n=400):
    """Fraction of light a perfect mirror-tinted metal (F = 1) returns in an all-white room."""
    a = rough ** 2
    u1, u2 = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n)
    ct = np.sqrt((1 - u1) / (1 + (a * a - 1) * u1)); st = np.sqrt(1 - ct ** 2); ph = 2 * PI * u2
    hx, hz = st * np.cos(ph), ct
    vx, vz = np.sqrt(1 - nv * nv), nv
    vh = vx * hx + vz * hz
    nl = 2 * vh * hz - vz
    ok = (nl > 0) & (vh > 0)
    w = np.where(ok, 4 * v_smith(nv, np.maximum(nl, 1e-6), a) * nl * vh / hz, 0)
    return w.mean()


# ---------- Fog ----------
def fog_optical_depth(y0, dy, t, density=0.0075, falloff=0.075):
    k = falloff * dy
    path = t if abs(k) < 1e-9 else (1 - np.exp(-k * t)) / k
    return density * np.exp(-falloff * y0) * path


def smin(a, b, k):
    h = max(k - abs(a - b), 0) / k
    return min(a, b) - 0.25 * k * h * h


def main():
    c = np.linspace(0, 1, 1001)
    assert np.allclose(linear_to_srgb(srgb_to_linear(c)), c, atol=1e-6)
    print(f"sRGB 0.5 is {float(srgb_to_linear(.5)):.3f} linear; linear 0.5 is {float(linear_to_srgb(.5)):.3f} sRGB")
    print(f"8-bit code 128 -> linear {float(srgb_to_linear(128/255)):.4f}; 18% gray -> code {float(linear_to_srgb(.18))*255:.0f}")
    print(f"codes below 10% linear: 8-bit linear {int(.1*255)}, 8-bit sRGB {int(linear_to_srgb(.1)*255)}")
    n = np.array([0.1, 1, 80, 100, 203, 1000, 4000, 10000])
    assert np.allclose(pq_decode(pq_encode(n)), n, rtol=1e-6)
    print("PQ signal:", {float(k): round(float(v), 3) for k, v in zip(n, pq_encode(n))})
    print("PQ 10-bit code at 80 nits:", round(float(pq_encode(80)) * 1023))
    print(f"HLG signal: 1/12 -> {float(hlg_encode(1/12)):.3f}, 0.265 -> {float(hlg_encode(.265)):.3f}, 1 -> {float(hlg_encode(1)):.4f}")
    # HLG on a 1000-nit display: display light = 1000 * scene^1.2 for grays
    scene = (203 / 1000) ** (1 / 1.2)
    print(f"HLG signal for 203 nits on a 1000-nit display: {float(hlg_encode(scene)):.3f}")
    print(f"scRGB for 1000 nits: {1000/80}")
    step = np.diff(pq_decode(np.array([np.floor(pq_encode(1) * 1023), np.floor(pq_encode(1) * 1023) + 1]) / 1023))
    print(f"one 10-bit PQ step near 1 nit: {100*float(step[0]):.2f}%")

    for r in (0.2, 0.5, 1.0):
        assert abs(ggx_is_normalized(r * r) - 1) < 1e-3
    print("GGX projected area = 1 for roughness 0.2, 0.5, 1.0")
    print("GGX peak:", {r: round(float(d_ggx(1, r * r)), 2) for r in (0.1, 0.3, 0.5, 1.0)})
    print("furnace, nv=0.7:", {r: round(float(furnace(r, .7)), 3) for r in (0.1, 0.3, 0.5, 0.8, 1.0)})
    print("Schlick, f0=.04:", {d: round(.04 + .96 * (1 - np.cos(np.radians(d))) ** 5, 3) for d in (0, 45, 60, 75, 85, 90)})
    for ior in (1.33, 1.5, 2.42):
        print(f"  ior {ior}: f0 = {((ior - 1) / (ior + 1)) ** 2:.3f}")
    print("Reinhard x/(1+x):", {x: round(x / (1 + x), 3) for x in (0.18, 1, 4, 16)})
    print("extended Reinhard, white 4:", {x: round(x * (1 + x / 16) / (1 + x), 3) for x in (0.18, 1, 2, 4)})

    for y0, dy, t in ((5, .1, 200), (5, -.05, 90), (5, 0, 60), (20, -.3, 40)):
        num = integrate.quad(lambda s: .0075 * np.exp(-.075 * (y0 + dy * s)), 0, t)[0]
        assert abs(num - fog_optical_depth(y0, dy, t)) < 1e-6
    print("fog integral matches numerical integration")
    print(f"fog at the tower (49 m, level ray from 5 m): {1-np.exp(-fog_optical_depth(5,0,49)):.2f}; at 300 m: {1-np.exp(-fog_optical_depth(5,0,300)):.2f}")
    print(f"smin(0.3, 0.3, 0.2) = {smin(.3,.3,.2):.3f}; smin(0.3, 0.6, 0.2) = {smin(.3,.6,.2):.3f}")
    print("float32 spacing at 1, 1000, 100000, 16777216:", [float(np.spacing(np.float32(v))) for v in (1, 1000, 1e5, 2 ** 24)])
    print("float16 spacing at 1, 100, 2048:", [float(np.spacing(np.float16(v))) for v in (1, 100, 2048)])
    print("blur taps, radius 30: 2D", 61 ** 2, "separable", 2 * 61)
    print("mip chain extra:", sum(.25 ** i for i in range(1, 12)))
    w, h = 3840, 2160
    print("4K pixels", w * h, "per second at 60:", w * h * 60, "| G-buffer 16 B/px:", w * h * 16 / 1e6, "MB; RGBA16F", w * h * 8 / 1e6)
    print("shadow texel, 12 m over 1024:", 12 / 1024)


if __name__ == "__main__":
    main()
