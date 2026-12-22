#version 300 es
// Bloom, step 2: one direction of a separable Gaussian blur.
precision highp float;
uniform sampler2D u_source;
uniform vec2 u_resolution;
uniform vec2 u_direction;    // (1,0) then (0,1)
uniform float u_sigma;       // in pixels of this target
out vec4 fragColor;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    int radius = int(ceil(3.0 * u_sigma));
    vec3 sum = vec3(0.0);
    float total = 0.0;
    for (int i = -radius; i <= radius; i++) {
        float x = float(i);
        float w = exp(-0.5 * x * x / (u_sigma * u_sigma));
        sum += w * texture(u_source, uv + x * u_direction / u_resolution).rgb;
        total += w;
    }
    fragColor = vec4(sum / total, 1.0);
}
