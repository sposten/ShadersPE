#version 300 es
// Gull Point: a lighthouse at dusk, built in stages. Set STAGE from 1 to 6.
//   1 hit or miss   2 normals and one light   3 materials, shadow, occlusion
//   4 sky and sea   5 fog and the beam        6 same image; post adds the rest
// Output is linear, unclamped light. composite.frag turns it into a picture.
precision highp float;
precision highp int;

#ifndef STAGE
#define STAGE 6
#endif

uniform vec2 u_resolution;   // pixels
uniform float u_time;        // seconds
uniform vec2 u_jitter;       // sub-pixel offset, for temporal anti-aliasing
uniform int u_frame;         // frame number, to vary the noise
out vec4 fragColor;

#include "common.glsl"

const float FAR = 400.0;
const vec3 LAMP = vec3(0.0, 23.2, 0.0);                 // meters
const vec3 SUN_DIR = normalize(vec3(-0.75, 0.13, -0.45)); // toward the glow
const vec3 SUN_COLOR = vec3(3.2, 1.45, 0.62);
const float BEAM_PERIOD = 12.0;                          // seconds per turn

// ---------- Shape ----------

// A cone frustum: radius shrinks from r0 to r1 over the height h.
float sdTaper(vec3 p, float r0, float r1, float h) {
    float t = clamp(p.y / h, 0.0, 1.0);
    float side = length(p.xz) - mix(r0, r1, t);
    float slant = h / sqrt(h * h + (r0 - r1) * (r0 - r1));
    return max(side * slant, max(-p.y, p.y - h));
}

float sdRocks(vec3 p) {
    float d = length((p - vec3(0.0, -1.5, 0.0)) / vec3(15.0, 5.2, 11.0)) - 1.0;
    d *= 5.2;
    d = smin(d, sdSphere(p - vec3(11.0, -2.2, 6.0), 4.6), 3.0);
    d = smin(d, sdSphere(p - vec3(-13.0, -2.6, 4.0), 4.2), 3.0);
    if (d < 2.0) {                                       // detail only up close
        d += 1.1 * fbm(p.xz * 0.35 + p.y * 0.3, 4);
        d += 0.25 * abs(gradientNoise(p.xy * 1.3 + p.z));
    }
    return d * 0.6;                                      // see Section 24
}

float sdHouse(vec3 p) {
    float walls = sdBox(p - vec3(0.0, 1.5, 0.0), vec3(3.2, 1.7, 2.2));
    vec3 q = p - vec3(0.0, 3.1, 0.0);
    float slopes = dot(vec2(abs(q.z), q.y), normalize(vec2(1.0, 1.25))) - 1.75;
    float roof = max(max(slopes, -q.y), abs(q.x) - 3.5);
    float chimney = sdBox(p - vec3(1.9, 4.7, 0.5), vec3(0.35, 1.0, 0.35));
    return min(min(walls, roof), chimney);
}

const int ROCK = 1, TOWER = 2, METAL = 3, GLASS = 4, HOUSE = 5, SEA = 6;

// Distance to the nearest surface, and which material it is.
float mapScene(vec3 p, out int material) {
    float d = sdRocks(p);
    material = ROCK;

    vec3 t = p - vec3(0.0, 3.0, 0.0);                    // tower base
    float tower = sdTaper(t, 2.7, 1.75, 18.0);
    if (tower < d) { d = tower; material = TOWER; }

    float metal = sdCylinder(t - vec3(0.0, 18.2, 0.0), 2.6, 0.2);      // gallery
    metal = min(metal, abs(sdCylinder(t - vec3(0.0, 19.2, 0.0), 2.5, 0.05)) - 0.04);
    metal = min(metal, sdTaper(t - vec3(0.0, 21.7, 0.0), 1.9, 0.15, 1.6));  // roof
    metal = min(metal, sdSphere(t - vec3(0.0, 23.5, 0.0), 0.3));
    float angle = atan(t.z, t.x);
    float bay = PI / 4.0;                                // eight window bars
    float a = mod(angle + 0.5 * bay, bay) - 0.5 * bay;
    vec2 bar = length(t.xz) * vec2(cos(a), sin(a)) - vec2(1.5, 0.0);
    metal = min(metal, max(length(bar) - 0.09, abs(t.y - 20.1) - 1.7));
    if (metal < d) { d = metal; material = METAL; }

    float glass = sdCylinder(t - vec3(0.0, 20.1, 0.0), 1.35, 1.6);
    if (glass < d) { d = glass; material = GLASS; }

    vec3 h = p - vec3(7.6, 2.0, 1.5);
    h.xz = mat2(0.94, 0.34, -0.34, 0.94) * h.xz;
    float house = sdHouse(h);
    if (house < d) { d = house; material = HOUSE; }
    return d;
}

float mapScene(vec3 p) { int unused; return mapScene(p, unused); }

// ---------- Ray marching ----------

int stepsUsed = 0;                                       // for the heat map

float march(vec3 ro, vec3 rd, float tMax, int steps, out int material) {
    float t = 0.05;
    for (int i = 0; i < steps; i++) {
        stepsUsed++;
        float d = mapScene(ro + rd * t, material);
        if (d < 0.0008 * t) return t;                    // about a pixel wide
        t += d;
        if (t > tMax) break;
    }
    material = 0;
    return -1.0;
}

vec3 sceneNormal(vec3 p, float t) {
    float e = 0.001 * max(t, 1.0);
    vec2 k = vec2(1.0, -1.0);                            // four taps, not six
    return normalize(k.xyy * mapScene(p + k.xyy * e) + k.yyx * mapScene(p + k.yyx * e) +
                     k.yxy * mapScene(p + k.yxy * e) + k.xxx * mapScene(p + k.xxx * e));
}

float softShadow(vec3 p, vec3 l) {
    float lit = 1.0;
    float t = 0.1;
    for (int i = 0; i < 40; i++) {
        float d = mapScene(p + l * t);
        lit = min(lit, 0.5 + 0.5 * d / (0.06 * t));      // how close did we pass?
        if (lit <= 0.0 || t > 60.0) break;
        t += clamp(d, 0.08, 4.0);
    }
    lit = max(lit, 0.0);
    return lit * lit * (3.0 - 2.0 * lit);
}

float occlusion(vec3 p, vec3 n) {
    float blocked = 0.0;
    float weight = 0.5;
    for (int i = 1; i <= 5; i++) {
        float h = 0.25 * float(i);
        blocked += weight * max(h - mapScene(p + n * h), 0.0) / h;
        weight *= 0.6;
    }
    return clamp(1.0 - blocked, 0.0, 1.0);
}

// ---------- Light ----------

vec3 skyColor(vec3 rd) {
    float up = max(rd.y, 0.0);
    float toward = 0.5 + 0.5 * dot(normalize(rd.xz + 1e-4), normalize(SUN_DIR.xz));
    vec3 zenith = vec3(0.020, 0.045, 0.13);
    vec3 horizon = mix(vec3(0.10, 0.13, 0.24), vec3(1.05, 0.42, 0.17), toward * toward);
    vec3 col = mix(horizon, zenith, 1.0 - exp(-5.0 * up));
    vec2 q = rd.xz / (up + 0.12);                        // project onto a cloud deck
    float cloud = smoothstep(0.0, 0.45, fbm(q * vec2(0.9, 1.6) + u_time * 0.004, 5));
    vec3 lit = mix(vec3(0.05, 0.06, 0.11), vec3(0.75, 0.30, 0.20), toward);
    return mix(col, lit, 0.6 * cloud * smoothstep(0.02, 0.25, up));
}

vec3 beamDir() {
    float a = 2.0 * PI * u_time / BEAM_PERIOD - 1.35;
    return vec3(cos(a), -0.02, sin(a));
}

void surface(int id, vec3 p, inout vec3 n, out vec3 base, out float metallic, out float rough) {
    base = vec3(0.5); metallic = 0.0; rough = 0.8;
    if (id == ROCK) {
        float v = 0.5 + fbm(p.xz * 1.2 + p.y, 3);
        base = mix(vec3(0.055, 0.05, 0.05), vec3(0.17, 0.15, 0.13), v);
        float wet = 1.0 - smoothstep(0.2, 1.4, p.y);
        base *= mix(1.0, 0.45, wet);
        rough = mix(0.85, 0.3, wet);
    } else if (id == TOWER) {
        float band = step(0.5, fract((p.y - 3.0) / 7.2 + 0.05));
        base = mix(vec3(0.78, 0.76, 0.70), vec3(0.035, 0.07, 0.19), band);
        base *= 0.92 + 0.3 * fbm(vec2(atan(p.z, p.x) * 6.0, p.y * 0.5), 3);
        rough = 0.6;
    } else if (id == METAL) {
        base = vec3(0.05, 0.055, 0.06); metallic = 0.6; rough = 0.42;
    } else if (id == HOUSE) {
        base = n.y > 0.35 ? vec3(0.09, 0.07, 0.07) : vec3(0.72, 0.68, 0.60);
        rough = 0.75;
    }
}

// Two lit windows on the camera side of the house.
float windows(vec3 p) {
    vec3 h = p - vec3(7.6, 2.0, 1.5);
    h.xz = mat2(0.94, 0.34, -0.34, 0.94) * h.xz;
    vec2 w = vec2(abs(h.x) - 1.5, h.y - 1.7);
    float pane = step(sdBox2(w, vec2(0.5, 0.6)), 0.0);
    float frame = step(0.05, abs(w.x)) * step(0.05, abs(w.y));
    return step(2.1, h.z) * pane * frame;
}

vec3 shade(int id, vec3 p, vec3 rd, float t) {
    vec3 n = sceneNormal(p, t);
#if STAGE == 2
    return vec3(0.7) * (0.12 + max(dot(n, normalize(vec3(-0.5, 0.6, 0.6))), 0.0));
#endif
    if (id == GLASS) return vec3(9.0, 6.6, 3.6);
    vec3 base; float metallic; float rough;
    surface(id, p, n, base, metallic, rough);
    float ao = occlusion(p, n);
    vec3 col = shadePBR(n, -rd, SUN_DIR, base, metallic, rough)
             * PI * SUN_COLOR * softShadow(p + n * 0.02 * max(1.0, 0.05 * t), SUN_DIR);
    vec3 ambient = mix(vec3(0.05, 0.05, 0.07), vec3(0.17, 0.22, 0.38), 0.5 + 0.5 * n.y);
    col += ambient * base * ao;
    if (id == HOUSE) col += windows(p) * vec3(3.2, 1.9, 0.75);
    vec3 toLamp = LAMP - p;                              // spill from the lamp room
    float d2 = dot(toLamp, toLamp);
    col += base * vec3(9.0, 6.6, 3.6) * max(dot(n, toLamp) / sqrt(d2), 0.0) / (d2 + 1.0) * ao;
    return col;
}

// ---------- Sea and air ----------

vec3 seaNormal(vec2 p, float t) {
    float e = 0.02 + 0.002 * t;
    vec2 q = p * 0.45 + vec2(0.15, 0.25) * u_time;
    float strength = 0.55 / (1.0 + 0.012 * t);           // flatten far waves
    float h = fbm(q, 4);
    float hx = fbm(q + vec2(e, 0.0), 4);
    float hz = fbm(q + vec2(0.0, e), 4);
    return normalize(vec3(-(hx - h) / e * strength, 1.0, -(hz - h) / e * strength));
}

vec3 fogColor(vec3 rd) {
    return skyColor(normalize(vec3(rd.x, 0.04, rd.z))) * 0.75;
}

// Exponential height fog, integrated exactly along the ray (Section 28).
float fogAmount(vec3 ro, vec3 rd, float t) {
    const float density = 0.0075, falloff = 0.075;
    float k = falloff * rd.y;
    float path = abs(k) < 1e-4 ? t : (1.0 - exp(-k * t)) / k;
    return 1.0 - exp(-density * exp(-falloff * ro.y) * path);
}

vec3 beamLight(vec3 ro, vec3 rd, float tMax) {
    const int STEPS = 48;
    float tEnd = min(tMax, 130.0);
    float dt = tEnd / float(STEPS);
    float t = dt * fract(ign(gl_FragCoord.xy) + 0.618034 * float(u_frame % 64));
    vec3 dir = beamDir();                                // jittered start: see Section 28
    float sum = 0.0;
    for (int i = 0; i < STEPS; i++) {
        vec3 q = ro + rd * t - LAMP;
        float along = abs(dot(q, dir));                  // both ends of the lamp
        float across = length(q - dir * dot(q, dir));
        float width = 0.45 + 0.045 * along;
        float core = exp(-2.0 * across * across / (width * width)) / (width * width);
        sum += core * exp(-0.012 * along) * dt;
        t += dt;
    }
    return 0.10 * sum * vec3(1.0, 0.80, 0.50);
}

// ---------- Putting it together ----------

vec3 render(vec3 ro, vec3 rd) {
    int id;
    float t = march(ro, rd, FAR, 160, id);
#if STAGE == 1
    return id > 0 ? vec3(0.9) : vec3(0.02);
#elif STAGE == 2
    return id > 0 ? shade(id, ro + rd * t, rd, t) : vec3(0.02);
#elif STAGE == 3
    return id > 0 ? shade(id, ro + rd * t, rd, t) : vec3(0.05, 0.06, 0.09);
#else
    vec3 col = skyColor(rd);
    float tSea = rd.y < 0.0 ? -ro.y / rd.y : -1.0;
    if (tSea > 0.0 && (id == 0 || tSea < t)) {           // the sea is nearest
        vec3 p = ro + rd * tSea;
        vec3 n = seaNormal(p.xz, tSea);
        vec3 r = reflect(rd, n);
        r.y = abs(r.y);
        int hitId;
        float tr = march(p + vec3(0.0, 0.05, 0.0), r, 80.0, 48, hitId);
        vec3 mirrored = hitId > 0 ? shade(hitId, p + r * tr, r, tr) : skyColor(r);
        float fresnel = 0.02 + 0.98 * pow(1.0 - max(dot(n, -rd), 0.0), 5.0);
        vec3 water = vec3(0.006, 0.022, 0.032);
        col = mix(water, mirrored, fresnel);
        id = SEA; t = tSea;
    } else if (id > 0) {
        col = shade(id, ro + rd * t, rd, t);
    } else {
        t = FAR;
    }
#if STAGE >= 5
    col = mix(col, fogColor(rd), fogAmount(ro, rd, t));
    col += beamLight(ro, rd, t);
#endif
    return col;
#endif
}

void main() {
    vec2 px = gl_FragCoord.xy + u_jitter;
    vec2 uv = (2.0 * px - u_resolution) / u_resolution.y;
    vec3 ro = vec3(-15.0, 5.0, 47.0);
    vec3 target = vec3(1.5, 11.0, 0.0);
    vec3 forward = normalize(target - ro);
    vec3 right = normalize(cross(forward, vec3(0.0, 1.0, 0.0)));
    vec3 up = cross(right, forward);
    vec3 rd = normalize(uv.x * right + uv.y * up + 2.1 * forward);
    fragColor = vec4(render(ro, rd), 1.0);
#ifdef SHOW_STEPS
    fragColor = vec4(vec3(float(stepsUsed)), 1.0);       // read back and color-mapped
#endif
}
