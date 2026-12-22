struct Uniforms {
    resolution: vec2f,       // canvas size in pixels
    time: f32,               // seconds since start
}
@group(0) @binding(0) var<uniform> u: Uniforms;

@vertex
fn vs(@builtin(vertex_index) i: u32) -> @builtin(position) vec4f {
    let p = vec2f(f32((i << 1u) & 2u), f32(i & 2u));   // one big triangle
    return vec4f(p * 2.0 - 1.0, 0.0, 1.0);
}

@fragment
fn fs(@builtin(position) pos: vec4f) -> @location(0) vec4f {
    var uv = pos.xy / u.resolution;
    uv.y = 1.0 - uv.y;                                 // WGSL's y points down
    let wave = 0.5 + 0.5 * sin(6.2831 * uv.x + u.time);
    let color = mix(vec3f(0.05, 0.12, 0.35), vec3f(0.95, 0.45, 0.10), wave * uv.y);
    return vec4f(color, 1.0);
}
