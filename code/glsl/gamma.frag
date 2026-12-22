#version 300 es
// Row 1: fade blended in sRGB. Row 2: the same fade blended in linear light.
// Row 3: a dark ramp quantized to few levels. Row 4: the same, dithered first.
precision highp float;
precision highp int;
uniform vec2 u_resolution;
out vec4 fragColor;

#include "common.glsl"

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    vec3 blue = vec3(0.10, 0.25, 0.95), orange = vec3(1.0, 0.55, 0.05);   // sRGB values
    float row = floor((1.0 - uv.y) * 4.0);
    vec3 c;
    if (row == 0.0) c = mix(blue, orange, uv.x);
    else if (row == 1.0) c = linearToSrgb(mix(srgbToLinear(blue), srgbToLinear(orange), uv.x));
    else {
        const float LEVELS = 24.0;
        float v = 0.05 + 0.30 * uv.x;
        if (row == 3.0) v += (ign(gl_FragCoord.xy) - 0.5) / LEVELS;
        c = vec3(floor(v * LEVELS + 0.5) / LEVELS);
    }
    if (fract((1.0 - uv.y) * 4.0) < 0.05) c = vec3(1.0);
    fragColor = vec4(c, 1.0);
}
