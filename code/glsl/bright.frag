#version 300 es
// Bloom, step 1: keep only the light above a soft threshold.
precision highp float;
uniform sampler2D u_source;
uniform vec2 u_resolution;   // of this (smaller) target
uniform float u_threshold;
out vec4 fragColor;

void main() {
    vec3 c = texture(u_source, gl_FragCoord.xy / u_resolution).rgb;
    c = min(c, vec3(50.0));                       // one hot pixel can't take over
    float peak = max(c.r, max(c.g, c.b));
    float keep = max(peak - u_threshold, 0.0) / max(peak, 1e-4);
    fragColor = vec4(c * keep, 1.0);
}
