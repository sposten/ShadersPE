#version 300 es
// Roughness from left to right; plastic on the top row, metal on the bottom.
precision highp float;
precision highp int;
uniform vec2 u_resolution;
uniform int u_model;         // 0 Lambert only, 1 PBR
out vec4 fragColor;

#include "common.glsl"

vec3 studio(vec3 d, float blur) {                        // a made-up room: soft boxes
    float w = 0.04 + 0.7 * blur;
    float top = smoothstep(0.75 - w, 0.75 + w, d.y);
    float side = smoothstep(0.80 - w, 0.80 + w, dot(d, normalize(vec3(-0.8, 0.2, 0.5))));
    float ground = smoothstep(-w, w, d.y);
    return mix(vec3(0.06), vec3(0.22), ground) + (2.0 * top + 1.6 * side) / (1.0 + 3.0 * blur);
}

void main() {
    vec2 cell = u_resolution / vec2(5.0, 2.0);
    vec2 id = floor(gl_FragCoord.xy / cell);
    vec2 p = (2.0 * fract(gl_FragCoord.xy / cell) - 1.0) * vec2(cell.x / cell.y, 1.0) / 0.86;
    vec3 col = vec3(0.93);
    float r2 = dot(p, p);
    if (r2 < 1.0) {
        vec3 N = vec3(p, sqrt(1.0 - r2));
        vec3 V = vec3(0.0, 0.0, 1.0);
        vec3 L = normalize(vec3(0.6, 0.7, 0.6));
        float rough = mix(0.08, 1.0, id.x / 4.0);
        float metal = 1.0 - id.y;
        vec3 base = metal > 0.5 ? vec3(0.95, 0.60, 0.32) : vec3(0.04, 0.15, 0.55);
        vec3 light = 2.5 * PI * vec3(1.0);
        vec3 c;
        if (u_model == 0) {
            c = base / PI * light * max(dot(N, L), 0.0) + 0.2 * base;
        } else {
            c = shadePBR(N, V, L, base, metal, rough) * light;
            vec3 f0 = mix(vec3(0.04), base, metal);
            vec3 F = f0 + (max(vec3(1.0 - rough), f0) - f0) * pow(1.0 - N.z, 5.0);
            c += (1.0 - F) * (1.0 - metal) * base * studio(N, 1.0);   // diffuse from the room
            c += F * studio(reflect(-V, N), rough);                   // mirror of the room
        }
        c = linearToSrgb(toneMapReinhard(c, 4.0));
        float edge = smoothstep(1.0, 1.0 - 3.0 * fwidth(r2), r2);
        col = mix(col, c, edge);
    }
    fragColor = vec4(col, 1.0);
}
