#version 300 es
// The last pass: exposure, bloom, vignette, tone map, sRGB, dither.
precision highp float;
precision highp int;
uniform sampler2D u_scene;
uniform sampler2D u_bloom;
uniform vec2 u_resolution;
uniform float u_exposure;
uniform float u_bloomAmount;
uniform float u_vignette;
out vec4 fragColor;

#include "common.glsl"

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    vec3 c = texture(u_scene, uv).rgb;
    c += u_bloomAmount * texture(u_bloom, uv).rgb;
    vec2 d = uv - 0.5;
    c *= 1.0 - u_vignette * dot(d, d);
    c = toneMapReinhard(c * u_exposure, 4.0);
    c = linearToSrgb(clamp(c, 0.0, 1.0));
    c += (ign(gl_FragCoord.xy) - 0.5) / 255.0;    // hide 8-bit banding
    fragColor = vec4(c, 1.0);
}
