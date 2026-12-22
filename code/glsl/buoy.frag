#version 300 es
precision highp float;
precision highp int;
uniform vec2 u_resolution;
uniform float u_time;
uniform int u_showField;     // 1 draws the raw distance field instead
out vec4 fragColor;

#include "common.glsl"

// A harbor buoy: a round float, a mast and a lamp, tilting on the swell.
float sdBuoy(vec2 p) {
    float hull = max(sdCircle(p - vec2(0.0, -0.25), 0.42), p.y + 0.12);
    float mast = sdSegment(p, vec2(-0.12, -0.12), vec2(0.0, 0.45)) - 0.03;
    mast = min(mast, sdSegment(p, vec2(0.12, -0.12), vec2(0.0, 0.45)) - 0.03);
    float lamp = sdCircle(p - vec2(0.0, 0.52), 0.10);
    return min(smin(hull, mast, 0.08), lamp);
}

void main() {
    vec2 p = (2.0 * gl_FragCoord.xy - u_resolution) / u_resolution.y;
    float tilt = 0.18 * sin(u_time * 0.8);
    p = mat2(cos(tilt), sin(tilt), -sin(tilt), cos(tilt)) * p;
    float d = sdBuoy(p);
    vec3 color;
    if (u_showField == 1) {
        color = d < 0.0 ? vec3(0.92, 0.35, 0.05) : vec3(0.15, 0.39, 0.92);
        color = mix(vec3(1.0), color, 0.25 + 0.65 * smoothstep(0.0, 0.8, abs(d)));
        float ring = abs(fract(d / 0.1 + 0.5) - 0.5) * 0.1;      // distance to a ring
        color *= mix(0.65, 1.0, smoothstep(0.0, 1.5 * fwidth(d), ring));
        color *= smoothstep(0.0, 3.0 * fwidth(d), abs(d));       // the outline itself
    } else {
        float aa = fwidth(d);                                    // one pixel, in d units
        float inside = 1.0 - smoothstep(-0.5 * aa, 0.5 * aa, d);
        vec3 sky = mix(vec3(0.80, 0.33, 0.14), vec3(0.08, 0.12, 0.30), 0.5 + 0.5 * p.y);
        float glow = 0.012 / (0.01 + dot(p - vec2(0.0, 0.52), p - vec2(0.0, 0.52)));
        color = mix(sky, vec3(0.012, 0.02, 0.05), inside);
        color += glow * vec3(1.0, 0.75, 0.4) * 0.5;
        color = linearToSrgb(min(color, 1.0));
    }
    fragColor = vec4(color, 1.0);
}
