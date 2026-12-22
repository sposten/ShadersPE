cbuffer Uniforms : register(b0) {
    float2 resolution;       // render target size in pixels
    float time;              // seconds since start
};

float4 main(float4 pos : SV_Position) : SV_Target {
    float2 uv = pos.xy / resolution;
    uv.y = 1.0 - uv.y;                                 // HLSL's y points down
    float wave = 0.5 + 0.5 * sin(6.2831 * uv.x + time);
    float3 color = lerp(float3(0.05, 0.12, 0.35), float3(0.95, 0.45, 0.10), wave * uv.y);
    return float4(color, 1.0);
}
