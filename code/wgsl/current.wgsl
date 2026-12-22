// Particles drifting on an ocean current, moved and drawn with compute shaders.
// Original code for The "Pro Enough" Guide to Shaders. CC BY-SA 4.0.
struct Params {
    width: u32,
    height: u32,
    count: u32,
    step: u32,
    time: f32,
    dt: f32,
    gain: f32,                 // brightness of the final picture
}
struct Particle { pos: vec2f, vel: vec2f }   // positions in units of canvas height

@group(0) @binding(0) var<uniform> params: Params;
@group(0) @binding(1) var<storage, read_write> particles: array<Particle>;
@group(0) @binding(2) var<storage, read_write> cells: array<atomic<u32>>;
@group(0) @binding(3) var<storage, read> counts: array<u32>;   // the same buffer, read-only

fn pcg(v: u32) -> u32 {
    let s = v * 747796405u + 2891336453u;
    let w = ((s >> ((s >> 28u) + 4u)) ^ s) * 277803737u;
    return (w >> 22u) ^ w;
}
fn random(seed: u32) -> f32 { return f32(pcg(seed) >> 8u) / 16777216.0; }

fn aspect() -> f32 { return f32(params.width) / f32(params.height); }

fn scatter(seed: u32) -> vec2f {
    return vec2f(random(2u * seed) * aspect(), random(2u * seed + 1u));
}

@compute @workgroup_size(64)
fn cs_start(@builtin(global_invocation_id) id: vec3u) {
    if (id.x >= params.count) { return; }
    particles[id.x] = Particle(scatter(id.x), vec2f(0.0));
}

@compute @workgroup_size(64)
fn cs_clear(@builtin(global_invocation_id) id: vec3u) {
    if (id.x < arrayLength(&cells)) { atomicStore(&cells[id.x], 0u); }
}

// A stream function: water flows along its contour lines, so it has no sinks.
fn stream(p: vec2f) -> f32 {
    let t = params.time * 0.2;
    return 0.050 * sin(5.0 * p.x + 1.3 * sin(3.0 * p.y + t))
         + 0.035 * sin(7.0 * p.y - 2.0 * p.x - t)
         + 0.012 * sin(17.0 * p.x + 11.0 * p.y + 2.0 * t);
}

@compute @workgroup_size(64)
fn cs_move(@builtin(global_invocation_id) id: vec3u) {
    if (id.x >= params.count) { return; }
    var q = particles[id.x];
    let e = 0.001;
    let dx = stream(q.pos + vec2f(e, 0.0)) - stream(q.pos - vec2f(e, 0.0));
    let dy = stream(q.pos + vec2f(0.0, e)) - stream(q.pos - vec2f(0.0, e));
    let current = vec2f(dy, -dx) / (2.0 * e);            // the slope, turned 90 degrees
    q.vel = mix(q.vel, current, 0.1);                    // light things take time to follow
    q.pos = fract((q.pos + q.vel * params.dt) / vec2f(aspect(), 1.0)) * vec2f(aspect(), 1.0);
    let luck = pcg(id.x ^ pcg(params.step));             // about 1 in 100 starts over
    if (luck % 100u == 0u) { q = Particle(scatter(luck), vec2f(0.0)); }
    particles[id.x] = q;

    let cell = vec2u(q.pos * f32(params.height));
    if (cell.x < params.width && cell.y < params.height) {
        atomicAdd(&cells[cell.y * params.width + cell.x], 1u);   // many threads, one cell
    }
}

@vertex
fn vs_full(@builtin(vertex_index) i: u32) -> @builtin(position) vec4f {
    return vec4f(vec2f(f32((i << 1u) & 2u), f32(i & 2u)) * 2.0 - 1.0, 0.0, 1.0);
}

@fragment
fn fs_show(@builtin(position) pos: vec4f) -> @location(0) vec4f {
    let cell = vec2u(pos.xy);
    let n = f32(counts[cell.y * params.width + cell.x]);
    let glow = 1.0 - exp(-n * 0.03 * params.gain);
    let color = mix(vec3f(0.004, 0.010, 0.035), vec3f(0.05, 0.28, 0.75), smoothstep(0.0, 0.6, glow));
    return vec4f(mix(color, vec3f(1.0, 0.80, 0.50), smoothstep(0.5, 1.0, glow)), 1.0);
}
