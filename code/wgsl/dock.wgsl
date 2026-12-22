// A small forward renderer: one shadow pass, then one lit pass.
// Original code for The "Pro Enough" Guide to Shaders. CC BY-SA 4.0.

struct Frame {
    view_proj: mat4x4f,        // world to camera clip space
    light_view_proj: mat4x4f,  // world to the light's clip space
    camera_pos: vec3f,
    constant_bias: f32,        // in the light's depth units
    to_light: vec3f,
    normal_bias: f32,          // in meters
    light_color: vec3f,
    filter_radius: f32,        // in shadow texels; 0 means one tap
    bumps: f32,                // strength of the normal detail
}

struct Object {
    model: mat4x4f,            // rotation, translation and uniform scale only
    base_color: vec4f,
    metallic: f32,
    roughness: f32,
    pattern: f32,              // 1 = planks with normal detail
}

@group(0) @binding(0) var<uniform> frame: Frame;
@group(0) @binding(1) var<storage, read> objects: array<Object>;
@group(1) @binding(0) var shadow_map: texture_depth_2d;
@group(1) @binding(1) var shadow_sampler: sampler_comparison;

struct VertexIn {
    @location(0) position: vec3f,
    @location(1) normal: vec3f,
    @location(2) uv: vec2f,
    @builtin(instance_index) instance: u32,
}

struct VertexOut {
    @builtin(position) clip: vec4f,
    @location(0) world: vec3f,
    @location(1) normal: vec3f,
    @location(2) uv: vec2f,
    @location(3) @interpolate(flat) id: u32,
}

@vertex
fn vs_shadow(v: VertexIn) -> @builtin(position) vec4f {
    return frame.light_view_proj * objects[v.instance].model * vec4f(v.position, 1.0);
}

@vertex
fn vs_main(v: VertexIn) -> VertexOut {
    let model = objects[v.instance].model;
    let world = model * vec4f(v.position, 1.0);
    var out: VertexOut;
    out.clip = frame.view_proj * world;
    out.world = world.xyz;
    out.normal = (model * vec4f(v.normal, 0.0)).xyz;
    out.uv = v.uv;
    out.id = v.instance;
    return out;
}

fn shadow(world: vec3f, n: vec3f) -> f32 {
    let p = world + n * frame.normal_bias;               // step off the surface
    let clip = frame.light_view_proj * vec4f(p, 1.0);
    let uv = clip.xy * vec2f(0.5, -0.5) + 0.5;           // orthographic: w is 1
    let depth = clip.z - frame.constant_bias;
    let texel = 1.0 / vec2f(textureDimensions(shadow_map));
    if (frame.filter_radius == 0.0) {
        return textureSampleCompareLevel(shadow_map, shadow_sampler, uv, depth);
    }
    var lit = 0.0;
    for (var y = -2; y <= 2; y++) {                      // 5x5 percentage-closer filter
        for (var x = -2; x <= 2; x++) {
            let offset = vec2f(f32(x), f32(y)) * 0.5 * frame.filter_radius * texel;
            lit += textureSampleCompareLevel(shadow_map, shadow_sampler, uv + offset, depth);
        }
    }
    return lit / 25.0;
}

const PI = 3.14159265;

fn shade_pbr(n: vec3f, v: vec3f, l: vec3f, base: vec3f, metallic: f32, rough: f32) -> vec3f {
    let h = normalize(v + l);
    let nl = max(dot(n, l), 0.0);
    let nv = max(dot(n, v), 1e-4);
    let nh = max(dot(n, h), 0.0);
    let vh = max(dot(v, h), 0.0);
    let a2 = max(rough * rough * rough * rough, 4e-6);   // alpha squared
    let d = nh * nh * (a2 - 1.0) + 1.0;
    let distribution = a2 / (PI * d * d);
    let visibility = 0.5 / max(nl * sqrt(nv * nv * (1.0 - a2) + a2)
                             + nv * sqrt(nl * nl * (1.0 - a2) + a2), 1e-5);
    let f0 = mix(vec3f(0.04), base, metallic);
    let fresnel = f0 + (1.0 - f0) * pow(1.0 - vh, 5.0);
    let diffuse = (1.0 - fresnel) * (1.0 - metallic) * base / PI;
    return (diffuse + distribution * visibility * fresnel) * nl;
}

// Height of a planked surface: rounded boards with grain running along x.
fn plank_height(uv: vec2f) -> f32 {
    let board = abs(fract(uv.y * 5.0) - 0.5) * 2.0;      // 0 mid-board, 1 at the gap
    let grain = sin(uv.x * 9.0 + 5.0 * sin(uv.y * 31.0)) * sin(uv.y * 190.0);
    return -0.030 * smoothstep(0.80, 1.0, board) + 0.0012 * grain;
}

// Tilt the normal by the slope of the height, in a frame built from derivatives.
fn bumped_normal(n: vec3f, world: vec3f, uv: vec2f, strength: f32) -> vec3f {
    let dpx = dpdx(world);
    let dpy = dpdy(world);
    let dux = dpdx(uv);
    let duy = dpdy(uv);
    let det = dux.x * duy.y - duy.x * dux.y;
    let t = (dpx * duy.y - dpy * dux.y) * sign(det);     // direction of +u
    let b = (dpy * dux.x - dpx * duy.x) * sign(det);     // direction of +v
    let e = 0.002;
    let h = plank_height(uv);
    let slope_u = (plank_height(uv + vec2f(e, 0.0)) - h) / e;
    let slope_v = (plank_height(uv + vec2f(0.0, e)) - h) / e;
    let tangent_normal = normalize(vec3f(-slope_u * strength, -slope_v * strength, 1.0));
    return normalize(tangent_normal.x * normalize(t) + tangent_normal.y * normalize(b)
                   + tangent_normal.z * n);
}

@fragment
fn fs_main(in: VertexOut) -> @location(0) vec4f {
    let object = objects[in.id];
    let geometric = normalize(in.normal);
    let bumped = bumped_normal(geometric, in.world, in.uv, frame.bumps);
    let n = select(geometric, bumped, object.pattern > 0.5 && frame.bumps > 0.0);
    let v = normalize(frame.camera_pos - in.world);
    let lit = shadow(in.world, geometric);
    let base = object.base_color.rgb;
    var color = shade_pbr(n, v, frame.to_light, base, object.metallic, object.roughness)
              * PI * frame.light_color * lit;
    let sky = mix(vec3f(0.10, 0.09, 0.08), vec3f(0.30, 0.38, 0.52), 0.5 + 0.5 * n.y);
    color += sky * mix(base, base * 0.7, object.metallic);
    return vec4f(color / (1.0 + color), 1.0);            // the sRGB target encodes for us
}
