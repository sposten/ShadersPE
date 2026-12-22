#include <metal_stdlib>
using namespace metal;

struct Uniforms {
    float2 resolution;       // drawable size in pixels
    float time;              // seconds since start
};

vertex float4 vs(uint i [[vertex_id]]) {
    float2 p = float2((i << 1) & 2, i & 2);            // one big triangle
    return float4(p * 2.0 - 1.0, 0.0, 1.0);
}

fragment float4 fs(float4 pos [[position]],
                   constant Uniforms &u [[buffer(0)]]) {
    float2 uv = pos.xy / u.resolution;
    uv.y = 1.0 - uv.y;                                 // Metal's y points down
    float wave = 0.5 + 0.5 * sin(6.2831 * uv.x + u.time);
    float3 color = mix(float3(0.05, 0.12, 0.35), float3(0.95, 0.45, 0.10), wave * uv.y);
    return float4(color, 1.0);
}
