#version 300 es
// Four panels: value noise, gradient noise, fBm, and domain-warped fBm.
precision highp float;
precision highp int;
uniform vec2 u_resolution;
out vec4 fragColor;

#include "common.glsl"

float warped(vec2 p) {
    vec2 q = vec2(fbm(p, 4), fbm(p + vec2(5.2, 1.3), 4));
    return fbm(p + 2.5 * q, 5);
}

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    vec2 p = vec2(fract(uv.x * 4.0), uv.y * u_resolution.y / (u_resolution.x / 4.0));
    int panel = int(floor(uv.x * 4.0));
    float v;
    if (panel == 0)      v = valueNoise(p * 7.0);
    else if (panel == 1) v = 0.5 + 0.8 * gradientNoise(p * 7.0);
    else if (panel == 2) v = 0.5 + 0.9 * fbm(p * 4.0, 6);
    else                 v = 0.5 + 0.9 * warped(p * 3.0);
    float edge = step(fract(uv.x * 4.0) * u_resolution.x / 4.0, 6.0) * step(0.5, float(panel));
    fragColor = vec4(mix(vec3(v), vec3(1.0), edge), 1.0);
}
