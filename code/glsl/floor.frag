#version 300 es
// A tiled floor stretching to the horizon, to compare texture filters.
precision highp float;
uniform sampler2D u_tiles;
uniform vec2 u_resolution;
out vec4 fragColor;

void main() {
    vec2 uv = (2.0 * gl_FragCoord.xy - u_resolution) / u_resolution.y;
    vec3 rd = normalize(vec3(uv.x, uv.y - 0.85, -1.6));
    float t = -1.0 / rd.y;                       // camera one meter up
    vec3 p = rd * t;
    vec3 color = texture(u_tiles, p.xz * 0.5).rgb;
    fragColor = vec4(rd.y < 0.0 ? color : vec3(1.0), 1.0);
}
