#version 300 es
precision highp float;

uniform vec2 u_resolution;   // canvas size in pixels
uniform float u_time;        // seconds since start
out vec4 fragColor;          // the color of this pixel

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;          // 0..1 across the canvas
    float wave = 0.5 + 0.5 * sin(6.2831 * uv.x + u_time);
    vec3 color = mix(vec3(0.05, 0.12, 0.35), vec3(0.95, 0.45, 0.10), wave * uv.y);
    fragColor = vec4(color, 1.0);
}
