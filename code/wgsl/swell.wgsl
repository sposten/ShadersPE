// A flat grid turned into a rolling sea by the vertex shader.
struct Frame {
    view_proj: mat4x4f,
    camera_pos: vec3f,
    time: f32,
    amount: f32,               // 0 = flat, 1 = full height
}
@group(0) @binding(0) var<uniform> frame: Frame;

struct VertexOut {
    @builtin(position) clip: vec4f,
    @location(0) world: vec3f,
    @location(1) normal: vec3f,
}

struct Wave { height: f32, slope: vec2f }

// One traveling sine: direction, wavelength (m), amplitude (m).
fn wave(p: vec2f, dir: vec2f, wavelength: f32, amplitude: f32) -> Wave {
    let k = 6.2831853 / wavelength;
    let speed = sqrt(9.81 / k);                          // deep-water waves
    let phase = k * (dot(dir, p) - speed * frame.time);
    return Wave(amplitude * sin(phase), amplitude * k * cos(phase) * dir);
}

@vertex
fn vs_main(@location(0) p: vec2f) -> VertexOut {
    let a = wave(p, normalize(vec2f(1.0, 0.3)), 9.0, 0.38);
    let b = wave(p, normalize(vec2f(0.5, -1.0)), 5.0, 0.16);
    let c = wave(p, normalize(vec2f(-0.7, -0.6)), 2.6, 0.06);
    let height = (a.height + b.height + c.height) * frame.amount;
    let slope = (a.slope + b.slope + c.slope) * frame.amount;
    var out: VertexOut;
    out.world = vec3f(p.x, height, p.y);
    out.normal = normalize(vec3f(-slope.x, 1.0, -slope.y));
    out.clip = frame.view_proj * vec4f(out.world, 1.0);
    return out;
}

@fragment
fn fs_main(in: VertexOut) -> @location(0) vec4f {
    let n = normalize(in.normal);
    let l = normalize(vec3f(-0.5, 0.45, -0.4));
    let v = normalize(frame.camera_pos - in.world);
    let shine = pow(max(dot(n, normalize(l + v)), 0.0), 60.0);
    let color = vec3f(0.03, 0.13, 0.32) * (0.25 + 1.1 * max(dot(n, l), 0.0)) + 0.6 * shine;
    return vec4f(color, 1.0);
}

@fragment
fn fs_wire() -> @location(0) vec4f {
    return vec4f(0.75, 0.85, 1.0, 1.0);
}
