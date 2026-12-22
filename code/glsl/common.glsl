// common.glsl: the small toolbox shared by the guide's GLSL shaders.
// Original code for The "Pro Enough" Guide to Shaders. CC BY-SA 4.0.

const float PI = 3.14159265359;

// ---------- Hashing and noise ----------

// One round of the PCG mixer (Melissa O'Neill's generator) on 32-bit integers.
uint pcg(uint v) {
    uint s = v * 747796405u + 2891336453u;
    uint w = ((s >> ((s >> 28u) + 4u)) ^ s) * 277803737u;
    return (w >> 22u) ^ w;
}

// Lattice point in, repeatable number in [0, 1) out.
float hash21(ivec2 p) {
    uint h = pcg(uint(p.x) + pcg(uint(p.y)));
    return float(h >> 8u) / 16777216.0;
}

float hash31(ivec3 p) {
    uint h = pcg(uint(p.x) + pcg(uint(p.y) + pcg(uint(p.z))));
    return float(h >> 8u) / 16777216.0;
}

// Smooth ramp with zero slope and zero curvature at both ends.
vec2 fade(vec2 t) { return t * t * t * (t * (t * 6.0 - 15.0) + 10.0); }

// Value noise: random heights at grid corners, blended. Range 0..1.
float valueNoise(vec2 p) {
    ivec2 i = ivec2(floor(p));
    vec2 f = fade(fract(p));
    float a = hash21(i);
    float b = hash21(i + ivec2(1, 0));
    float c = hash21(i + ivec2(0, 1));
    float d = hash21(i + ivec2(1, 1));
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

// Gradient noise: random slopes at grid corners, blended. Roughly -0.7..0.7.
float slope(ivec2 corner, vec2 offset) {
    float angle = 2.0 * PI * hash21(corner);
    return dot(vec2(cos(angle), sin(angle)), offset);
}

float gradientNoise(vec2 p) {
    ivec2 i = ivec2(floor(p));
    vec2 f = fract(p);
    vec2 w = fade(f);
    float a = slope(i, f);
    float b = slope(i + ivec2(1, 0), f - vec2(1.0, 0.0));
    float c = slope(i + ivec2(0, 1), f - vec2(0.0, 1.0));
    float d = slope(i + ivec2(1, 1), f - vec2(1.0, 1.0));
    return mix(mix(a, b, w.x), mix(c, d, w.x), w.y);
}

// Fractal sum: each octave is finer and quieter than the last.
float fbm(vec2 p, int octaves) {
    float sum = 0.0;
    float amp = 0.5;
    for (int i = 0; i < octaves; i++) {
        sum += amp * gradientNoise(p);
        p = mat2(1.6, 1.2, -1.2, 1.6) * p + 17.3;   // rotate and double
        amp *= 0.5;
    }
    return sum;
}

// ---------- Color ----------

vec3 srgbToLinear(vec3 c) {
    return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}

vec3 linearToSrgb(vec3 c) {
    c = max(c, 0.0);
    return mix(12.92 * c, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
}

float luminance(vec3 linearColor) {
    return dot(linearColor, vec3(0.2126, 0.7152, 0.0722));
}

// Extended Reinhard: 'white' is the luminance that lands exactly on 1.0.
vec3 toneMapReinhard(vec3 c, float white) {
    float l = luminance(c);
    float mapped = l * (1.0 + l / (white * white)) / (1.0 + l);
    return c * (mapped / max(l, 1e-5));
}

// Interleaved gradient noise (Jorge Jimenez, 2014): cheap, evenly spread.
float ign(vec2 pixel) {
    return fract(52.9829189 * fract(dot(pixel, vec2(0.06711056, 0.00583715))));
}

// ---------- 2D and 3D distance functions ----------

float sdCircle(vec2 p, float r) { return length(p) - r; }

float sdBox2(vec2 p, vec2 halfSize) {
    vec2 d = abs(p) - halfSize;
    return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0);
}

float sdSegment(vec2 p, vec2 a, vec2 b) {
    vec2 ab = b - a;
    float t = clamp(dot(p - a, ab) / dot(ab, ab), 0.0, 1.0);
    return length(p - (a + t * ab));
}

float sdSphere(vec3 p, float r) { return length(p) - r; }

float sdBox(vec3 p, vec3 halfSize) {
    vec3 d = abs(p) - halfSize;
    return length(max(d, 0.0)) + min(max(d.x, max(d.y, d.z)), 0.0);
}

// Upright cylinder: a 2D box in (distance from axis, height).
float sdCylinder(vec3 p, float r, float halfHeight) {
    return sdBox2(vec2(length(p.xz), p.y), vec2(r, halfHeight));
}

// Union that melts shapes together over a distance k.
float smin(float a, float b, float k) {
    float h = max(k - abs(a - b), 0.0) / k;
    return min(a, b) - 0.25 * k * h * h;
}

// ---------- Physically based reflectance ----------

float D_GGX(float NoH, float alpha) {
    float a2 = alpha * alpha;
    float d = NoH * NoH * (a2 - 1.0) + 1.0;
    return a2 / (PI * d * d);
}

// Smith visibility, height-correlated: G already divided by 4 NoL NoV.
float V_Smith(float NoV, float NoL, float alpha) {
    float a2 = alpha * alpha;
    float gv = NoL * sqrt(NoV * NoV * (1.0 - a2) + a2);
    float gl = NoV * sqrt(NoL * NoL * (1.0 - a2) + a2);
    return 0.5 / max(gv + gl, 1e-5);
}

vec3 F_Schlick(float VoH, vec3 f0) {
    return f0 + (1.0 - f0) * pow(1.0 - VoH, 5.0);
}

// Light leaving toward V, per unit of light arriving from L, times NoL.
vec3 shadePBR(vec3 N, vec3 V, vec3 L, vec3 baseColor, float metallic, float roughness) {
    vec3 H = normalize(V + L);
    float NoL = max(dot(N, L), 0.0);
    float NoV = max(dot(N, V), 1e-4);
    float NoH = max(dot(N, H), 0.0);
    float VoH = max(dot(V, H), 0.0);
    float alpha = max(roughness * roughness, 0.002);

    vec3 f0 = mix(vec3(0.04), baseColor, metallic);
    vec3 F = F_Schlick(VoH, f0);
    vec3 specular = D_GGX(NoH, alpha) * V_Smith(NoV, NoL, alpha) * F;
    vec3 diffuse = (1.0 - F) * (1.0 - metallic) * baseColor / PI;
    return (diffuse + specular) * NoL;
}
