# The "Pro Enough" Guide to Shaders & Real-Time Graphics

**By Sam Posten, ProEnough LLC** · [proenough.com](https://proenough.com) · Edition 1.0 (December 2026) · Free under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

Welcome! A shader is a small program that answers one question, "what color is this pixel?", a few million times per frame. That's the whole job. Every reflection in a game, every glowing button, every fake ocean and every blurred window behind a menu comes from somebody writing that small program. It's one of the few corners of programming where five lines of code give you something you'd hang on a wall.

It also has a reputation for being dark magic. The code people share is dense, full of numbers nobody explains, and when it breaks you get a black screen and no error message. This guide takes the magic apart. There's no trick in here that you can't rebuild from a sketch on paper once you've seen where it comes from.

You don't need to be a rendering engineer. You need to be **Pro Enough**: able to read a shader and say what each line does, write your own effects from a blank file, light a surface so it looks right and not merely bright, know which color space a number is in, and stay calm when the screen goes black. That's enough to make a game look the way you want, to build visuals for a website, and to have a real conversation with a graphics engineer.

The guide has five parts. **Part 1** covers what shaders are, the four languages you'll meet, and how to think in pixels. **Part 2** draws with pure math: shapes, noise, and color done right, including HDR displays. **Part 3** is about surfaces: vertices, textures, physically based light, and shadows. **Part 4** is one project from a blank file to a finished picture: **Gull Point**, a lighthouse at dusk in fog, built in six stages. **Part 5** covers the working world: post-processing, compute shaders, modern renderers, ray tracing, speed, debugging, flash safety, and a playbook for black screens.

**Prerequisites:** you've written some code in any language, and you remember that $\sin$ goes up and down. If vectors and dot products are fuzzy, *The "Pro Enough" Guide to 3D Math & Transformations* fixes that, and it covers cameras and matrices in depth so this guide doesn't have to. *The "Pro Enough" Guide to Modern GPU Design* explains the hardware underneath.

**What was tested.** Every GLSL, WGSL, HLSL and Metal listing here was compiled, and every rendered picture came from running the guide's own shaders, on one Mac with an Apple M5 Max. The HLSL was compiled with Microsoft's compiler but not drawn, since that needs Windows, and the HDR window code was type-checked but not shown on a display. Other GPUs may differ in small ways, and Section 39 covers the usual ones.

*Last updated: December 2026. The math in here is decades old and will outlive us all. Browser support for WebGPU, shading-language versions, HDR support and vendor upscalers change every few months, so check the official docs before you rely on a specific version.*

---

## Part 1: Foundations

<style>p:has(> img:only-child) { break-after: avoid; } .mermaid-figure:has(+ p > em:first-child) { break-after: avoid; }</style>

### 1. What a Shader Is (And the 90-Second History Lesson)

#### The One Idea

Imagine a stadium crowd doing a card stunt. Fifty thousand people each hold up one colored card, and from across the field you see a picture. Nobody in the crowd can see the picture. Each person has one instruction sheet, the same for everyone, that says something like "if your seat number is in the left half, hold up blue."

A **fragment shader** is that instruction sheet. (A **fragment** is a pixel in the making. This guide says "pixel" when the difference doesn't matter.) Every pixel runs the same program at the same time. The only thing that differs is the seat number: the pixel's coordinates. A pixel can't ask its neighbor what color it picked, and it can't remember what it did last frame.

That sounds limiting, and it is. It's also why it's fast. A 4K screen has about 8.3 million pixels. At 60 frames a second, that's roughly 500 million runs of your program every second. A GPU manages it because no pixel ever waits for another.

So the skill you're learning is a change of viewpoint. In ordinary code you say "draw a circle here." In a shader you say "I'm the pixel at (212, 87). Am I inside the circle?" Once that flip feels natural, most of the rest is detail.

#### Why You'll Want This

- **Games:** engines such as Unity, Unreal and Godot all let you write custom shaders. That's where a game's look comes from.
- **The web:** animated backgrounds, product viewers, maps and data visualizations with millions of points.
- **Apps and video:** blurs, transitions, filters, color grading.
- **Any heavy parallel job:** the same skills carry over to compute shaders (Section 32), which don't have to draw anything.

#### The 90-Second Origin Story

1. **1984: shade trees.** Rob Cook, at Lucasfilm, described surfaces as small trees of operations you could rearrange, where earlier renderers had one fixed formula.
2. **1985: noise.** Ken Perlin published a way to make computer pictures look less like computer pictures, by adding controlled randomness. You'll write your own version in Section 9.
3. **1988: RenderMan.** Pixar published an interface with a real shading language. The word "shader" in the modern sense comes from here. Frames took minutes or hours, which was fine for film.
4. **2001: real time.** NVIDIA's GeForce 3 and DirectX 8 let ordinary PCs run tiny programs per vertex and per pixel. "Tiny" meant a handful of instructions in something close to assembly.
5. **2002 to 2004: real languages.** HLSL arrived with DirectX 9, and GLSL became part of OpenGL 2.0. Now you could write `color * light` and let a compiler worry.
6. **2013: Shadertoy.** Pol Jeremias and Inigo Quilez launched a website where you type a pixel shader and see it run. A generation learned from it, one tab at a time.
7. **2014 to 2016: new APIs.** Metal, Direct3D 12 and Vulkan gave programmers lower-level control of the GPU, and compute shaders became ordinary tools.
8. **2023 onward: WebGPU.** Browsers began shipping a modern GPU interface with its own language, WGSL. By late 2025 it had reached all the major browser engines.

> **Try It Yourself (3 mins):** On paper, draw an 8 by 8 grid. Number the columns and rows 0 to 7 from the bottom left. Now be the shader: color in every square where `(x - 3.5)² + (y - 3.5)² < 9`. Don't think about circles. Take each square in turn and do the arithmetic. How many squares did you fill?

### 2. Setting Up Your Shader Lab

You can start with a browser and a text editor. No engine, no install.

#### The Fastest Start

The code for this guide lives in its repository, `github.com/sposten/ShadersPE`. Download it, open a terminal in the `code` folder, and start a tiny web server:

```bash
cd code
python3 -m http.server 8000
```

Then open `http://localhost:8000/viewer/`. You'll see the lighthouse from Part 4. Pick another shader from the menu, edit its file in `code/glsl/` with any editor, and press **Reload shader**. If your edit has a mistake, the error appears under the picture with the line that caused it, and the last working version keeps running. Press Ctrl+C in the terminal when you're finished.

The server matters. If you open the HTML file directly, the browser won't let it load the shader files next to it.

#### The Other Tools Worth Having

| Tool | What it's for | Cost |
| :--- | :--- | :--- |
| **This guide's viewer** | Editing GLSL files with your own editor | Free |
| **Shadertoy** | Browsing and experimenting in one page | Free |
| **Python with `moderngl` or `wgpu`** | Rendering to image files, automated tests | Free |
| **A game engine's shader editor** | Effects inside a real game | Varies |
| **RenderDoc, PIX, Xcode** | Looking inside a frame (Section 37) | Free |

To render without a browser, install **uv**, a Python tool runner, and try:

```bash
uv run --with moderngl --with numpy --with pillow python glslhost.py glsl/buoy.frag buoy.png
uv run --with moderngl --with numpy --with pillow python lighthouse.py gull.png --stage 6
```

That's exactly how this guide's pictures were made.

#### About Copying From Shadertoy

Shadertoy is a wonderful library and a legal trap. Its terms say that a shader with no license of its own falls under a default Creative Commons license that forbids commercial use and requires you to share changes under the same license. Read a shader to learn the idea, then write your own version. If you want to use somebody's code, check the comment at the top of it, and ask when in doubt. All the code in this guide was written for it, and it's CC BY-SA 4.0 like the text.

> [!TIP]
> **Keep the edit-to-picture loop under two seconds.** Shader writing is half programming and half painting. You'll try forty values for one number, and the speed of that loop matters more than which tool you pick.

> **Try It Yourself (5 mins):** Start the viewer and choose `hello`. Open `code/glsl/hello.frag`, change one of the numbers in the first color, and reload. Then break it on purpose: delete a semicolon, reload, and read the error. Which line number does it report, and is that the line you broke?

### 3. The Pipeline From a Programmer's View

A GPU draws triangles. You hand it a list of corner points and two programs, and it does the rest. *The "Pro Enough" Guide to Modern GPU Design* opens up the hardware (its Section 14). Here's the version you need to write code.

```mermaid
flowchart LR
    A["Your app: buffers, textures, a draw call"] --> B["Vertex shader: where does this corner go?"]
    B --> C["Rasterizer: which pixels does the triangle cover?"]
    C --> D["Fragment shader: what color is this pixel?"]
    D --> E["Depth test and blending"]
    E --> F["Render target: the screen or a texture"]
```

*Figure 1. The path of a triangle. You write the vertex and fragment boxes; the rest is configured.*

**The vertex shader** runs once per corner. It takes a position from your mesh and says where on the screen it lands. It can also pass values along: a normal, a texture coordinate, a color.

**The rasterizer** is fixed hardware. It works out which pixels each triangle covers. For each one it blends the three corners' values, so a pixel halfway between two corners gets halfway values. Those blended inputs used to be called **varyings**, and you'll still hear the word.

**The fragment shader** runs for each covered pixel and returns a color. The **depth test** then decides whether that pixel is hidden behind something already drawn. Usually the hardware can make that check before your shader runs and skip the work.

#### One Big Triangle

For the first half of this guide, there's no mesh. We want a program to run on every pixel, so we draw one triangle large enough to cover the whole screen and put all the interesting work in the fragment shader:

```glsl
#version 300 es
void main() {
    // Corners at (-1,-1), (3,-1) and (-1,3): the screen fits inside.
    vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
    gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
}
```

The vertex shader has no input at all. It works out three corners from the vertex number. Why one triangle and not two forming a rectangle? Two triangles share a diagonal edge, and GPUs shade pixels in 2 by 2 blocks, so the blocks along that edge get processed twice. One triangle has no seam.

#### What Your Program Sees

A shader has four kinds of input, and most confusion comes from mixing them up:

- **Built-ins** come from the hardware, such as the pixel's position.
- **Interpolated values** come from the vertex shader and are different at every pixel.
- **Uniforms** come from your app and are the same for every pixel in the draw: the time, the camera, a slider.
- **Textures and buffers** are big blocks of memory you can look things up in.

The output is a color, written to a **render target**. That's often the screen, but it can equally be a texture that the next shader reads. Chaining those is called making **passes**, and nearly every effect in Part 5 is built that way.

> **Try It Yourself (3 mins):** The three corners of the big triangle come from `gl_VertexID` values 0, 1 and 2. Work through the bit arithmetic by hand and write down `p` and the final position for each. Which corner of the screen do all three share as their nearest?

### 4. Four Languages, One Shader

There are four shading languages you'll meet, and here's the good news: they're dialects. If you can read one, you can read all of them after an hour of grumbling about vector names.

| Language | Used by | Vectors look like | File you'll see |
| :--- | :--- | :--- | :--- |
| **GLSL** | OpenGL, WebGL, Vulkan, Shadertoy, close to Godot's | `vec3`, `mat4` | `.frag`, `.vert`, `.glsl` |
| **HLSL** | Direct3D, Unity, Unreal, also Vulkan | `float3`, `float4x4` | `.hlsl`, `.fx` |
| **MSL** | Metal on Apple devices | `float3`, `float4x4` | `.metal` |
| **WGSL** | WebGPU in browsers and native apps | `vec3f`, `mat4x4f` | `.wgsl` |

#### The Same Shader, Four Times

Here's `hello`, a color gradient with a moving wave. First GLSL, the language most of this guide uses for pixel shaders:

```glsl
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
```

The fragment stage in WGSL. Types are spelled out after names, and inputs are tagged with `@` attributes:

```wgsl
struct Uniforms {
    resolution: vec2f,       // canvas size in pixels
    time: f32,               // seconds since start
}
@group(0) @binding(0) var<uniform> u: Uniforms;

@fragment
fn fs(@builtin(position) pos: vec4f) -> @location(0) vec4f {
    var uv = pos.xy / u.resolution;
    uv.y = 1.0 - uv.y;                                 // WGSL's y points down
    let wave = 0.5 + 0.5 * sin(6.2831 * uv.x + u.time);
    let color = mix(vec3f(0.05, 0.12, 0.35), vec3f(0.95, 0.45, 0.10), wave * uv.y);
    return vec4f(color, 1.0);
}
```

HLSL. The words after colons are **semantics**: they tell the hardware what a value is for. `mix` is called `lerp`:

```hlsl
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
```

And Metal, which is C++ with extra attributes in double brackets. Here's the fragment function:

```metal
#include <metal_stdlib>
using namespace metal;

struct Uniforms {
    float2 resolution;       // drawable size in pixels
    float time;              // seconds since start
};

fragment float4 fs(float4 pos [[position]],
                   constant Uniforms &u [[buffer(0)]]) {
    float2 uv = pos.xy / u.resolution;
    uv.y = 1.0 - uv.y;                                 // Metal's y points down
    float wave = 0.5 + 0.5 * sin(6.2831 * uv.x + u.time);
    float3 color = mix(float3(0.05, 0.12, 0.35), float3(0.95, 0.45, 0.10), wave * uv.y);
    return float4(color, 1.0);
}
```

The script `check_languages.py` draws the GLSL, WGSL and Metal versions and compares every pixel. The largest difference on our test Mac was about 0.0000001, which is rounding. It also compiles the HLSL with DXC, Microsoft's compiler.

#### The Differences That Bite

- **Which way is up?** In GLSL's `gl_FragCoord`, y = 0 is the bottom row. In the other three it's the top. That's why three of the listings flip `uv.y`.
- **Numbers and types.** WGSL won't mix integers and floats for you, and neither will GLSL ES. Write `2.0`, not `2`, in floating-point math. It's the most common error in this guide's first hour.
- **`atan`.** GLSL overloads `atan(y, x)`. HLSL and WGSL call it `atan2(y, x)`.
- **`mod`.** GLSL's `mod(-1.0, 3.0)` is 2. HLSL's and Metal's `fmod`, and WGSL's `%`, give -1. Patterns that repeat across zero will break when you port them.
- **Matrices.** Order, storage and constructors all differ. *3D Math & Transformations* has a section on this one mess (its Section 6).
- **Data layout.** In WGSL, a `vec3f` followed by another `vec3f` in a struct leaves a 4-byte hole. If a uniform arrives as garbage, suspect alignment first.

#### Which Should You Learn?

Follow your platform. For the web's present, GLSL through WebGL 2. For the web's future, WGSL. For Unity, Unreal or Direct3D, HLSL. For Apple-only apps, Metal. If you have no platform yet, start with GLSL. Most tutorials and shared shaders use it, and it runs in every browser today.

You'll also hear of **Slang**, an open-source language close to HLSL that compiles to all of the above. It's now hosted by Khronos, the group behind Vulkan. It's a sensible pick for a new engine that has to run everywhere. Under the hood, Vulkan drivers don't read any of these. They read **SPIR-V**, a compact binary format that compilers produce.

> [!NOTE]
> **Where things stand in December 2026:** Shader Model 6.10 for HLSL reached general release this month, Apple's Metal Shading Language specification is at version 4.1, and WebGPU and WGSL are published by the W3C as Candidate Recommendation drafts. You won't need any of the newest features here. Everything in this guide sticks to basics that have been around for years.

> **Try It Yourself (10 mins):** Port this GLSL line to WGSL and HLSL by hand: `vec3 c = mix(a, b, mod(x, 2.0));` where `a` and `b` are colors and `x` may be negative. Then decide what `%` or `fmod` would do for `x = -0.5`, and write a version that matches GLSL.

### 5. Thinking in Pixels: Coordinates and Uniforms

Nearly every shader starts with the same three lines, and they're all about getting comfortable coordinates.

#### From Pixels to Something Useful

`gl_FragCoord.xy` gives you the pixel's position, counted from the bottom left. The first pixel is at (0.5, 0.5), not (0, 0), because the hardware reports the pixel's center. Raw pixel numbers are awkward, since your picture would change size on every screen. So you normalize:

```glsl
vec2 toUnit(vec2 pixel, vec2 resolution) {
    return pixel / resolution;                         // 0..1 in both directions
}

vec2 toCentered(vec2 pixel, vec2 resolution) {
    return (2.0 * pixel - resolution) / resolution.y;  // (0,0) in the middle
}
```

The first is good for gradients and for reading textures. The second is what you want for drawing shapes. Zero is in the center, y runs from -1 to 1, and x runs as far as the screen is wide. Because both axes are divided by the *height*, a circle stays round on any screen. Divide each by its own size and your circles become eggs.

#### Uniforms Are Your Knobs

Uniforms are the only way the outside world talks to your shader. Your app sets them before each draw. The names are up to you. This guide uses `u_resolution` and `u_time`, and on Shadertoy the same things are called `iResolution` and `iTime`.

Here's what setting them looks like from JavaScript with WebGL 2, for a compiled `program`:

```js
gl.useProgram(program);
gl.uniform2f(gl.getUniformLocation(program, "u_resolution"), canvas.width, canvas.height);
gl.uniform1f(gl.getUniformLocation(program, "u_time"), performance.now() / 1000);
gl.drawArrays(gl.TRIANGLES, 0, 3);
```

Two habits will save you hours:

1. **Set `u_resolution` from the canvas's real pixel size.** On a high-density display, the canvas can have two or three times as many pixels as its size in the page. Use `canvas.width`, not the CSS width.
2. **Don't be surprised by missing uniforms.** If your shader declares a uniform but never uses it, the compiler removes it, and asking for its location gives you nothing. That's not an error.

#### Moving, Scaling and Rotating Space

Here's the second mental flip. To move a shape right, you subtract from the coordinate. To make it bigger, you divide. You aren't moving the shape. You're moving the graph paper underneath the question.

```glsl
vec2 rotate(vec2 p, float angle) {
    float c = cos(angle), s = sin(angle);
    return mat2(c, s, -s, c) * p;      // columns first: (c, s), then (-s, c)
}

float ring(vec2 p, float time) {
    p -= vec2(0.4, 0.0);               // the ring's center is now at x = 0.4
    p = rotate(p, -time);              // spin the paper back; the shape spins forward
    p /= 0.5;                          // half-size shape
    return abs(length(p * vec2(1.0, 1.6)) - 1.0);
}
```

GLSL fills a matrix **column by column**. `mat2(c, s, -s, c)` isn't laid out the way you'd write it on paper, and getting it backward spins things the wrong way. When a rotation goes the wrong direction, that's why.

#### Swizzles

Vectors have a party trick called **swizzling**: you can ask for components in any order. `p.xy`, `p.yx`, `color.rgb`, `v.xxx` are all fine. `.xyzw` and `.rgba` are two names for the same four slots. It isn't only shorthand. `p.yx` in one step replaces a temporary variable and a swap.

> **Try It Yourself (5 mins):** On a 1920 by 1080 canvas, what does `toCentered` give for the center of the screen, the top-right corner and the bottom-left corner? Then change `hello.frag` to show `fragColor = vec4(fract(p * 4.0), 0.0, 1.0)` with `p` from `toCentered`. Are the cells square?

### 6. Shaping Functions: Your Drawing Vocabulary

Once a pixel knows where it is, you bend that number into the look you want. A handful of small functions do nearly all the bending, and experienced shader writers think in their graphs.

![Six small graphs: step, smoothstep, clamp, fract, sine and the exponential and power curves, each from zero to one](figures/fig01_shaping.svg)

*Figure 2. The vocabulary. Read each graph as "coordinate in, brightness out."*

| Function | What it does | Reach for it when |
| :--- | :--- | :--- |
| `step(edge, x)` | 0 below the edge, 1 from it on | You want a hard cut |
| `smoothstep(a, b, x)` | An S-shaped ramp from 0 to 1 | Soft edges, fades |
| `clamp(x, 0.0, 1.0)` | Cuts off anything outside | Keeping a number legal |
| `mix(a, b, t)` | Slides from a to b | Blending anything |
| `fract(x)` | Keeps the part after the decimal point | Repeating patterns |
| `floor(x)` | Drops it | Which cell am I in? |
| `abs(x)` | Folds negatives over | Mirror symmetry |
| `sin(x)` | Waves | Motion that loops |
| `exp(-k * x)` | Fast fall, long tail | Glow, fog, anything natural |
| `pow(x, n)` | Bends a 0..1 curve | Tightening a highlight |

#### `smoothstep` Is Worth Understanding

It's a clamp followed by $3t^2 - 2t^3$. That little polynomial starts flat, ends flat, and passes through one half in the middle. Flat ends matter because your eye is good at spotting a sudden change of slope. A straight ramp shows a faint line where it begins. An S-curve hides it.

One warning: always write the smaller number first. `smoothstep(0.8, 0.2, x)` is undefined in the GLSL specification, even though many GPUs happen to give the reversed ramp. Write `1.0 - smoothstep(0.2, 0.8, x)`.

#### Repeat and Vary

`fract` and `floor` are a pair. One tells you where you are inside a tile, the other tells you which tile. Together they turn one drawing into a thousand different ones:

```glsl
vec3 portholes(vec2 p, float time) {
    vec2 cell = floor(p * 4.0);                       // which tile
    vec2 local = fract(p * 4.0) - 0.5;                // where in it, -0.5..0.5
    float phase = dot(cell, vec2(1.7, 2.9));          // a different start for each
    float radius = 0.28 + 0.06 * sin(time + phase);
    float glass = 1.0 - smoothstep(radius, radius + 0.02, length(local));
    float rim = smoothstep(0.05, 0.03, abs(length(local) - radius));
    vec3 color = mix(vec3(0.10, 0.13, 0.20), vec3(0.95, 0.62, 0.25), glass);
    return mix(color, vec3(0.60, 0.66, 0.75), rim);
}
```

Look closely, because there's a bug in there on purpose. The `rim` line calls `smoothstep` with the bigger number first.

#### Build in Layers

Notice the shape of that function. Start with a background color. For each thing you want to add, compute a **mask** between 0 and 1, then `mix` toward the new color by the mask. Nearly every 2D shader is a stack of those lines. Name your masks after what they are (`glass`, `rim`, `glow`) and the code explains itself.

When you can't tell what a value is doing, show it. `fragColor = vec4(vec3(glass), 1.0);` paints the mask as gray. That's your `print` statement for the rest of the guide.

> **Try It Yourself (10 mins):** Fix the `rim` line. Then predict each result before you compute it: `smoothstep(0.2, 0.8, 0.5)`, `smoothstep(0.0, 1.0, 0.25)`, `fract(-0.25)`, and `step(0.5, 0.5)`.

## Part 2: Drawing With Math

### 7. Signed Distance Fields in 2D

If you learn one technique from this guide, make it this one. A **signed distance field**, or **SDF**, is a function that takes a point and returns how far away the nearest edge of a shape is. The sign tells you which side you're on: negative inside, positive outside, zero on the edge.

A plain "am I inside?" test gives you a yes or a no. A distance gives you the edge, a soft edge, an outline, a glow, a drop shadow and a way to melt shapes together, all from the same number.

#### The Three You'll Use Constantly

A **circle** is the distance to its center, minus its radius:

```glsl
float sdCircle(vec2 p, float r) { return length(p) - r; }
```

A **box** needs a little more thought. Fold the plane into one corner with `abs`, since the box is symmetric. Then subtract the half-size. If both results are positive, you're off the corner, and the distance is the length of that vector. If only one is, you're off a side. If neither is, you're inside, and the nearest wall is the larger of the two negative numbers.

```glsl
float sdBox2(vec2 p, vec2 halfSize) {
    vec2 d = abs(p) - halfSize;
    return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0);
}
```

A **line segment** asks: what's the closest point on the line from a to b? Project onto the line, keep the answer between the two ends, and measure.

```glsl
float sdSegment(vec2 p, vec2 a, vec2 b) {
    vec2 ab = b - a;
    float t = clamp(dot(p - a, ab) / dot(ab, ab), 0.0, 1.0);
    return length(p - (a + t * ab));
}
```

Subtract a constant from any SDF and the shape swells by that much, with rounded corners. So `sdSegment(p, a, b) - 0.03` is a thick line with round ends, and `sdBox2(p, size) - 0.05` is a rounded box.

#### Combining Shapes

| You want | You write | In words |
| :--- | :--- | :--- |
| Both shapes | `min(a, b)` | The nearer edge wins |
| Only the overlap | `max(a, b)` | You're only in if you're in both |
| a with b cut out | `max(a, -b)` | Flip b inside out, then overlap |
| An outline | `abs(a) - width` | Distance to the edge itself |
| Melted together | `smin(a, b, k)` | A `min` with a rounded corner |

The last one is the crowd-pleaser. Plain `min` has a crease where the two distances are equal. A **smooth minimum** notices when they're close and dips a little lower, filling the crease with a fillet:

```glsl
float smin(float a, float b, float k) {
    float h = max(k - abs(a - b), 0.0) / k;
    return min(a, b) - 0.25 * k * h * h;
}
```

If a and b differ by more than k, `h` is zero and you get plain `min`. When they're equal, you get `k / 4` less than either.

#### A Harbor Buoy

Here's a real shape from those parts: a round hull with its top sliced off, two mast legs, and a lamp.

```glsl
float sdBuoy(vec2 p) {
    float hull = max(sdCircle(p - vec2(0.0, -0.25), 0.42), p.y + 0.12);
    float mast = sdSegment(p, vec2(-0.12, -0.12), vec2(0.0, 0.45)) - 0.03;
    mast = min(mast, sdSegment(p, vec2(0.12, -0.12), vec2(0.0, 0.45)) - 0.03);
    float lamp = sdCircle(p - vec2(0.0, 0.52), 0.10);
    return min(smin(hull, mast, 0.08), lamp);
}
```

![Left: a buoy shape with evenly spaced distance rings spreading outward, blue outside and orange inside. Right: the same shape as a dark silhouette with a glowing lamp at sunset](figures/fig02_buoy.jpg)

*Figure 3. One function, two ways to look at it. On the left, orange is inside (negative), blue is outside, and the rings are evenly spaced distances.*

Drawing the rings is the best debugging habit in SDF work. In a healthy field, they're evenly spaced. If they bunch up or spread out, your "distance" isn't really a distance. That's harmless for filling a shape, but it breaks outlines, and it breaks the ray marching in Part 4.

> [!NOTE]
> **Some of these are approximations.** `max` and `smin` give the right edge but only a lower bound on the distance away from it. That's usually fine. The real distance is never smaller than what you're told, so nothing is ever skipped over.

> **Try It Yourself (10 mins):** Work out `sdBox2` for a box with half-size (2, 1) at the points (5, 5), (0, 3) and (1, 0). Then write a crescent moon with two circles, and turn it into a 0.02-wide outline.

### 8. Crisp Edges: Anti-Aliasing by Hand

You have a distance. Now you need a color. The obvious way is `step(d, 0.0)`: inside is 1, outside is 0. It works, and it looks terrible. Every edge that isn't perfectly vertical or horizontal becomes a staircase. That's **aliasing**, and it's what happens when you ask a yes-or-no question of a square that's half covered.

What you want is **coverage**: how much of this pixel is inside the shape? An SDF gives you that nearly free. If the edge passes through the middle of the pixel, coverage is about one half. Half a pixel further in, it's one. Half a pixel out, it's zero. So you need a ramp exactly one pixel wide.

#### How Big Is a Pixel?

That depends on your coordinates, your zoom and your screen. The GPU can tell you. Because it shades pixels in 2 by 2 blocks, it can compare a value with the one next door. `dFdx(d)` is the change across one pixel to the right, `dFdy(d)` is the change up, and `fwidth(d)` is the sum of both sizes. If `d` is measured in your units, `fwidth(d)` tells you roughly how many of them fit in a pixel.

```glsl
float coverage(float d) {
    float aa = fwidth(d);                              // one pixel, in d units
    return 1.0 - smoothstep(-0.5 * aa, 0.5 * aa, d);   // 1 inside, 0 outside
}
```

Use that, never `step`, for every edge you draw. It stays one pixel soft at any zoom.

`fwidth` adds two sizes together, so on diagonal edges it overestimates by up to about 40 percent and the line looks a touch softer. When that bothers you, use `length(vec2(dFdx(d), dFdy(d)))`.

#### Where It Goes Wrong

Derivatives compare neighbors, so anything that jumps between neighbors produces nonsense. Two classics:

- **After `fract`.** At a tile's border, the coordinate leaps from 1 back to 0. The derivative there is enormous, and you see a thin line along every seam. Take the derivative of the coordinate *before* `fract`, and use that.
- **Inside an `if`.** If one pixel of a block takes a branch and its neighbor doesn't, there's nothing to compare. The result is undefined in GLSL, and WGSL's compiler rejects code where it can't rule that out. Compute derivatives first, then branch.

#### Glows and Soft Shadows for Free

Once you have a distance, soft effects are one more line. A glow falls off with distance from the edge. A drop shadow is the same shape, evaluated at a shifted point, with a wide ramp:

```glsl
vec3 card(vec2 p, vec3 background) {
    float d = sdBox2(p, vec2(0.6, 0.35)) - 0.05;
    float shadow = sdBox2(p - vec2(0.03, -0.05), vec2(0.6, 0.35)) - 0.05;
    vec3 color = background * mix(0.55, 1.0, smoothstep(-0.02, 0.15, shadow));
    color += vec3(0.15, 0.35, 0.95) * exp(-14.0 * max(d, 0.0)) * 0.4;
    return mix(color, vec3(0.93), coverage(d));
}
```

Text works this way too. Many engines store each letter as a small texture of distances. A tiny image can then be drawn at any size with sharp edges, because the ramp is computed fresh for each pixel.

> **Try It Yourself (5 mins):** Open `buoy.frag` and replace the `smoothstep` for `inside` with `step(d, 0.0)`. Look closely at the hull. Then multiply `aa` by 10 and look again. What does each change tell you about what `aa` controls?

### 9. Noise: Controlled Randomness

Perfect shapes look fake. Nothing real is perfectly flat or evenly colored. **Noise** is the cure: a function that looks random but is smooth, repeatable, and gives the same answer every time for the same point. The repeatable part matters. If a rock's bumps changed every frame, it would boil.

#### Step One: A Hash

A **hash** turns a grid position into a number that looks random. You'll see this one-liner all over the internet: take the sine of something, multiply by 43758.5453, keep the fraction. It mostly works, but different GPUs compute `sin` of large numbers slightly differently, so your picture changes from machine to machine. Modern shading languages have real integers, so use them:

```glsl
uint pcg(uint v) {
    uint s = v * 747796405u + 2891336453u;
    uint w = ((s >> ((s >> 28u) + 4u)) ^ s) * 277803737u;
    return (w >> 22u) ^ w;
}

float hash21(ivec2 p) {
    uint h = pcg(uint(p.x) + pcg(uint(p.y)));
    return float(h >> 8u) / 16777216.0;
}
```

That's a round of **PCG**, a well-studied random number generator by Melissa O'Neill. You don't need to follow the constants. They stir the bits. Integer math gives the same result on every GPU.

#### Step Two: Smooth It Out

A hash alone is TV static. **Value noise** puts a random height at each corner of a grid and blends between them. The blend uses a smooth ramp, for the same reason `smoothstep` beats a straight line:

```glsl
vec2 fade(vec2 t) { return t * t * t * (t * (t * 6.0 - 15.0) + 10.0); }

float valueNoise(vec2 p) {
    ivec2 i = ivec2(floor(p));
    vec2 f = fade(fract(p));
    float a = hash21(i);
    float b = hash21(i + ivec2(1, 0));
    float c = hash21(i + ivec2(0, 1));
    float d = hash21(i + ivec2(1, 1));
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
```

It works, but look at the first panel of Figure 4. You can see the squares. **Gradient noise**, Perlin's idea, puts a random *slope* at each corner instead. The value at every corner is zero, and the hills land between them, where your eye can't find the grid as easily. The version in `common.glsl` differs from the one above only in what it asks each corner.

![Four gray noise textures side by side: blocky value noise, rounder gradient noise, cloudlike fBm, and swirling warped fBm](figures/fig03_noise.jpg)

*Figure 4. The noise family, from the shader `noise.frag`. Each one is built from the one before.*

#### Step Three: Stack It

Real things have detail at several sizes: a mountain has ridges, the ridges have boulders, the boulders have grit. So you add up copies of the noise. Each copy, called an **octave**, is twice as fine and half as strong as the last. The sum is **fractal Brownian motion**, or **fBm**:

```glsl
float fbm(vec2 p, int octaves) {
    float sum = 0.0;
    float amp = 0.5;
    for (int i = 0; i < octaves; i++) {
        sum += amp * gradientNoise(p);
        p = mat2(1.6, 1.2, -1.2, 1.6) * p + 17.3;   // rotate and double
        amp *= 0.5;
    }
    return sum;
}
```

The matrix doubles the frequency and also rotates by about 37 degrees (check: $\sqrt{1.6^2 + 1.2^2} = 2$). Without the rotation, the grids of all the octaves line up and you start seeing horizontal and vertical streaks.

#### Step Four: Bend It

**Domain warping** feeds noise into noise. You use one fBm to push the coordinates around, then sample another. You get marble, smoke, and gas-giant weather from two lines:

```glsl
float warped(vec2 p) {
    vec2 q = vec2(fbm(p, 4), fbm(p + vec2(5.2, 1.3), 4));
    return fbm(p + 2.5 * q, 5);
}
```

#### What It Costs

Count the work. One gradient noise needs four hashes. Six octaves make 24. A warped version with 4 + 4 + 5 octaves makes 52, for every pixel, every frame. In a full-screen effect that's fine on a desktop and painful on a phone. The usual fix is to bake the noise into a texture once and read it back.

> **Try It Yourself (10 mins):** In `noise.frag`, change the last panel's `2.5` to 0, then 1, then 8, and watch where it stops looking like marble. Then work out, on paper, the largest value five octaves of a noise with range -1 to 1 could reach, given amplitudes 0.5, 0.25, and so on.

### 10. Color Done Right: Linear Light and sRGB

This section fixes the most common mistake in graphics. The symptom is that everything looks *almost* right: shadows too harsh, blends muddy, highlights chalky. The cause is doing arithmetic on numbers that aren't amounts of light.

#### The Number 128 Is Not Half as Bright as 255

Your eye is far better at telling dark shades apart than bright ones. If an 8-bit image stored light directly, it would waste codes on highlights you can't distinguish and run out in the shadows. So images store a bent version. The standard bend is called **sRGB**.

Run the numbers. The middle value, 0.5 in an image file, stands for about 0.214 of full light. Real half brightness is stored as about 0.735. Look at the dark end, below 10 percent of full light. A linear 8-bit scale has 25 codes there, and sRGB has 89.

This bending is loosely called **gamma**. The exact curve has a short straight piece near black and a power curve after it:

```glsl
vec3 srgbToLinear(vec3 c) {
    return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}

vec3 linearToSrgb(vec3 c) {
    c = max(c, 0.0);
    return mix(12.92 * c, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
}
```

People often use `pow(c, vec3(2.2))` as a shortcut. It's close, except in the deepest shadows.

#### The Rule

Light adds. If two lamps shine on a wall, the wall gets the sum of their light. That's only true for real amounts of light, called **linear** values. So:

1. **Decode** colors to linear when they come in.
2. Do **all** your math in linear: lighting, blending, blurring, averaging.
3. **Encode** to sRGB once, at the very end.

![Four horizontal strips: a blue to orange fade that is dull in the middle, the same fade blended in linear light and brighter, a dark gray ramp with visible bands, and the same ramp dithered and smooth](figures/fig04_blend_dither.jpg)

*Figure 5. The top two strips blend the same blue and orange. Only the space they're blended in is different. The bottom two belong to Section 13.*

#### Let the Hardware Do It

You rarely need to call those functions yourself. Create a color texture with an **sRGB format** (names contain `srgb`, as in `rgba8unorm-srgb` in WebGPU), and the GPU decodes on every read, before filtering. Write to a render target with an sRGB format, and it encodes on every write and even blends in linear light. It's free, and it's more accurate than doing it by hand.

But only for *color*. Normal maps, roughness, height and masks aren't colors. They're data that happens to live in an image, and they're already linear. Load a normal map as sRGB and your lighting will be subtly wrong in a way that takes an afternoon to find.

| Texture | Load as |
| :--- | :--- |
| Base color, emissive, painted UI | sRGB |
| Normal, roughness, metallic, height, occlusion, masks | Linear |
| Lighting results, HDR images | Linear, floating point |

#### The Two Ways to Get It Wrong

- **Too dark and contrasty:** you did lighting in linear but forgot to encode at the end.
- **Washed out and pale:** you encoded twice, once in the shader and once through an sRGB target.

Check which one you have before touching any light's brightness. Turning up the sun to hide a missing encode is how projects end up with a sun set to 14.

#### Gamut: Which Red?

One more idea. (1, 0, 0) means "all the red this space has," and different spaces have different reds. The set of colors a space can describe is its **gamut**. sRGB is the smallest you'll meet. **Display P3**, on most phones and laptops from recent years, is noticeably wider. **BT.2020**, used by HDR video, is wider still. Converting between them takes a 3 by 3 matrix, applied to linear values. Get it wrong by *skipping* the matrix and your colors look too vivid on a wide screen, or too dull the other way around.

> **Try It Yourself (5 mins):** Average black and white two ways. First average the stored values 0 and 1, and work out how much light the result emits. Then average the light, and work out what gets stored. Which one matches a fine black and white checkerboard seen from across the room?

### 11. Tone Mapping: Fitting the World on a Screen

In linear light, there's no reason to stop at 1. A sheet of white paper in your scene might be 1.0, a lamp 20, and the sun thousands. That's **high dynamic range**, or **HDR**, rendering: you keep the real values in floating-point textures while you work. But an ordinary screen has a brightest white, so something has to give.

If you do nothing, the hardware clips. Everything above 1 becomes flat white. Worse, colors clip one channel at a time. A bright orange of (4, 1.5, 0.4) becomes (1, 1, 0.4), which is yellow. Fire that turns yellow and flat in the middle is a clipping problem.

#### Exposure First

Before anything clever, multiply the whole picture by one number, just as a camera sets its exposure. It decides what counts as white. Photographers count in **stops**: one stop up is double. `color * exp2(stops)` gives you a slider that feels natural.

#### Then a Curve

A **tone map** squeezes an unlimited range into 0 to 1, bending more as things get brighter. The simplest is Reinhard's: $x / (1 + x)$. It leaves darks nearly alone, sends 1 to 0.5, and never quite reaches white. That's its problem. Nothing is ever truly bright, so pictures look a bit gray. The extended version picks a scene value that lands exactly on white:

$$
f(x) = \frac{x\,(1 + x/w^2)}{1 + x}
$$

![Left: three tone curves, a clipped line, Reinhard, and an extended curve that reaches white at four. Right: the PQ and HLG signal curves against display brightness, crossing near 30 nits](figures/fig05_curves.svg)

*Figure 6. Left: three ways to handle values above 1. Right: how two HDR video signals encode brightness, for Section 12.*

Apply the curve to **luminance**, the perceived brightness, and scale the color to match. That keeps the hue steady:

```glsl
float luminance(vec3 linearColor) {
    return dot(linearColor, vec3(0.2126, 0.7152, 0.0722));
}

vec3 toneMapReinhard(vec3 c, float white) {
    float l = luminance(c);
    float mapped = l * (1.0 + l / (white * white)) / (1.0 + l);
    return c * (mapped / max(l, 1e-5));
}
```

The three weights say how much each primary contributes to how bright something looks. Green does most of the work and blue hardly any.

#### The Named Ones

| Tone map | Character |
| :--- | :--- |
| **Reinhard** | Simple, soft, slightly flat |
| **ACES** and fits of it | Film-like contrast, strong; saturated colors can shift hue |
| **AgX** | Gentler; very bright colors fade toward white, as film does |
| **Khronos PBR Neutral** | Leaves ordinary colors alone, so a product looks like its photo |

There's no correct answer here. It's a creative choice, and you should make it early, because every material and light you tune afterward is tuned *through* it.

> [!IMPORTANT]
> **The order at the end of a frame:** add bloom, apply exposure, tone map, encode to sRGB, dither. Bloom works on real light, so it goes before the curve. User interface goes on top afterward, or your white buttons turn gray.

> **Try It Yourself (5 mins):** With white set to 4, compute the extended curve for x = 1, 2 and 4 by hand. Then take the orange (4, 1.5, 0.4), find its luminance, and work out whether `toneMapReinhard(c, 4.0)` still leaves any channel above 1. What should the final pass do about that?

### 12. HDR Output: EDR, PQ and HLG

The last section squeezed bright light into an ordinary screen. Many screens now have room to spare. Recent phones, laptops, monitors and TVs can show highlights several times brighter than the white of a web page. This section explains how to use that without hurting anybody's eyes.

First, untangle two uses of one word. **HDR rendering** means your math goes above 1. You should do it always, for every display. **HDR output** means the *screen* goes above white. It's optional.

#### Nits and Headroom

Brightness is measured in candelas per square meter, or **nits**. A typical laptop shows white at a few hundred nits. **Headroom** is how much brighter than white the screen can go right now. If white is at 200 nits and the peak is 1,000, the headroom is 5.

"Right now" matters. Turn up your laptop's brightness and white gets closer to the peak, so headroom shrinks. In a bright room with the slider at maximum, it may drop to 1: no HDR at all. Your shader has to handle every value.

#### Two Philosophies

**Relative:** 1.0 is whatever white is, and larger numbers are multiples of it. Apple calls this **EDR**, for extended dynamic range. HDR canvases in browsers work the same way. It mixes easily with normal interfaces, and it's the friendliest to program: keep your existing pipeline, and let highlights run past 1.

**Absolute:** a number means an exact brightness. **PQ** (the *perceptual quantizer*, standard ST 2084) covers 0 to 10,000 nits on a curve shaped by human vision. It's what HDR10 video uses. Windows also offers **scRGB**, a linear floating-point format where 1.0 means 80 nits on an HDR display, so 1,000 nits is 12.5.

The third name you'll hear is **HLG**, *hybrid log-gamma*, designed by broadcasters. It's relative, and an old TV shows it as a passable normal picture.

```glsl
// Light in nits to a PQ signal, constants from ST 2084 / BT.2100.
vec3 pqEncode(vec3 nits) {
    vec3 y = pow(clamp(nits / 10000.0, 0.0, 1.0), vec3(0.1593017578125));
    return pow((0.8359375 + 18.8515625 * y) / (1.0 + 18.6875 * y), vec3(78.84375));
}

// Scene light, 0..1, to an HLG signal, constants from BT.2100.
vec3 hlgEncode(vec3 e) {
    vec3 low = sqrt(3.0 * e);
    vec3 high = 0.17883277 * log(max(12.0 * e - 0.28466892, 1e-6)) + 0.55991073;
    return mix(low, high, step(1.0 / 12.0, e));
}
```

A few anchor values are worth knowing. In PQ, 100 nits is a signal of about 0.51, 203 nits is 0.58, and 1,000 nits is 0.75. Half the signal range goes to the darkest 1 percent of the brightness range, because that's where you can see differences.

That 203 isn't random. It's the level the ITU, the body behind broadcast standards, recommends for **reference white**: paper, subtitles, menus. Put your white near there and save the rest for things that actually glow.

#### How to Ask for It

| Platform | Format | Then tell the system |
| :--- | :--- | :--- |
| **macOS, Metal** | `rgba16Float` | `wantsExtendedDynamicRangeContent = true` and an extended linear color space |
| **Windows, D3D** | 16-bit float (scRGB) | It's the default color space for that format |
| **Windows, D3D** | 10-bit (HDR10) | Set the color space to PQ with BT.2020 |
| **Web, WebGPU** | `rgba16float` | `toneMapping: { mode: "extended" }` |

On a Mac, the layer setup looks like this. It comes from `metal/EDRView.swift`, which was type-checked but not run on a display:

```swift
let layer = CAMetalLayer()
layer.device = device
layer.pixelFormat = .rgba16Float                       // can hold values above 1
layer.colorspace = CGColorSpace(name: CGColorSpace.extendedLinearDisplayP3)
layer.wantsExtendedDynamicRangeContent = true
```

In a browser, check first with the media query `(dynamic-range: high)`. Support is uneven, so test on real devices. CSS also has a property called `dynamic-range-limit`, so a page can keep HDR content from blinding people. It isn't in every browser yet.

#### Tone Mapping With Headroom

You still need a tone map. You just aim it at a different ceiling. Keep everything up to a "knee" exactly as it is, and roll off smoothly from there to the headroom:

```glsl
vec3 toneMapHeadroom(vec3 c, float headroom) {
    float peak = max(c.r, max(c.g, c.b));
    float knee = 0.8;                                  // below this, change nothing
    if (peak <= knee) return c;
    float room = headroom - knee;
    float over = peak - knee;
    float mapped = knee + room * over / (over + room); // slope 1 at the knee
    return c * (mapped / peak);
}
```

With headroom 1 it's an ordinary tone map. With headroom 4, lamps glow. The same shader serves both, and the interface never changes brightness.

> [!CAUTION]
> **Bright isn't better.** A white page at 1,000 nits in a dark room hurts. Use HDR for small things: a lamp, a glint, a spark. Keep large areas near reference white, and give people a way to turn it off. The flash rules in Section 38 matter more here, because every flash is brighter.

> **Try It Yourself (5 mins):** Windows says white should be at 200 nits, and your swap chain is scRGB. What number do you write for white? What do you write for an 800-nit spark? Then run `toneMapHeadroom` by hand for a gray of 5.0, once with headroom 1 and once with headroom 4.

### 13. Banding and Dithering

You've made a beautiful soft gradient and it has stripes in it. That's **banding**. An 8-bit channel has 256 levels. Stretch a dark sky over a thousand pixels using only ten of them, and each level becomes a band a hundred pixels wide. Your eye exaggerates the edges between flat areas, so you see lines that hardly exist.

#### The Fix Is Noise

It sounds wrong, but adding a tiny bit of noise before rounding makes the picture *better*. Say the true value is 10.3. Rounding gives 10 everywhere, and the 0.3 is lost. Add a random amount between -0.5 and 0.5 first, and about 30 percent of the pixels round to 11 while the rest round to 10. From a normal distance your eye averages them to 10.3. That's **dithering**.

The bottom two strips of Figure 5 show the same ramp with the same few levels. Only the last one is dithered.

White noise works but looks sandy. You want noise that's spread evenly, with no clumps. A favorite is one line, from Jorge Jimenez, called **interleaved gradient noise**:

```glsl
float ign(vec2 pixel) {
    return fract(52.9829189 * fract(dot(pixel, vec2(0.06711056, 0.00583715))));
}

vec3 dither(vec3 encoded, vec2 pixel) {
    return encoded + (ign(pixel) - 0.5) / 255.0;       // half a step either way
}
```

**Blue noise** textures are better still. They're precomputed images whose randomness has no low frequencies, so there are no blotches to notice.

#### Rules of Thumb

- **Dither last,** after the sRGB encode, and scale it to the step size of the target. For 8 bits that's 1/255. For 10 bits it's 1/1023.
- **Dither once.** Every place you store to 8 bits can band, so keep intermediate results in 16-bit float.
- **Fog, vignettes, glows and night skies** are where you'll see it. Those are the slow, dark gradients.
- **Video compression undoes it.** Encoders smooth away fine noise, so a gradient that's clean in your game may band in a trailer. A little visible film grain survives better.

The same trick hides other shortcuts. Later in this guide you'll take 48 steps through fog where you'd like 500, and jitter the start of each pixel's walk. It's dithering again: trade a visible pattern for fine noise, then let your eye, a blur, or the next few frames average it away.

> **Try It Yourself (5 mins):** A sky fades from code 12 to code 28 over 1,600 pixels. How wide is each band? What if the display took 10-bit values? Then open `gamma.frag` in the viewer, set `LEVELS` to 8, and see how far dithering can be pushed.

## Part 3: Surfaces and Light

### 14. Vertex Shaders and Displacement

So far we've drawn on one big triangle. Real scenes are made of **meshes**: thousands of small triangles, each corner carrying a position, a **normal** (which way the surface faces) and a texture coordinate. *The "Pro Enough" Guide to 3D Modeling* shows how they're made.

The vertex shader's main job is the trip from the model's own coordinates to the screen, usually written as one line: `projection * view * model * position`. *3D Math & Transformations* derives every piece of it (its Sections 7 to 12), so take the matrix as given here and look at what else you can do on the way.

#### Moving Vertices

A vertex shader may put a vertex anywhere. Flags wave, grass bends, a flat grid becomes an ocean, and the CPU never touches the mesh. From here on, the examples that need a mesh are in WGSL, because WebGPU is where new web graphics is heading.

This is the heart of `swell.wgsl`, a sea made of three traveling waves:

```wgsl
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
```

![Left: a flat blue grid seen in perspective. Right: the same grid rolling in waves, with highlights](figures/fig06_swell.jpg)

*Figure 7. The mesh never changes. A flat grid goes in, and a sea comes out.*

#### The Normal Has to Move Too

This is the part people forget. If you push the vertices around but keep the old normals, the lighting still thinks the surface is flat, and your ocean looks like a photo of waves printed on a tablecloth. When the shape has a formula, the slope does too. For a height field, the normal is (-slope in x, 1, -slope in z), normalized. When there's no neat formula, sample the height at two nearby points and subtract.

One more thing about normals: if a model is stretched unevenly, its normals need a different matrix from its positions (*3D Math*, Section 5). Uniform scale and rotation are safe.

#### Limits to Remember

- **You only get as much detail as you have vertices.** A wave narrower than two grid cells can't be drawn. Put small ripples in the fragment shader as normals (Section 19) and big swells here.
- **The shadow pass has to move things too.** If the flag waves but its shadow doesn't, the depth-only vertex shader is missing the same displacement.
- **Culling doesn't know.** Your engine skips objects whose bounding box is off screen. Displace a vertex outside the box and the object will vanish near the edge of the view.

Two bigger tools exist for changing geometry on the GPU. **Tessellation** splits triangles more finely. **Mesh shaders** replace the whole front end with something like a compute shader that outputs small batches of triangles. WebGPU's core feature set has neither, and you can go a long way without them.

> **Try It Yourself (5 mins):** A wave has a wavelength of 9 m and an amplitude of 0.38 m. What's its steepest slope? What's the fastest it can travel, by the formula in the listing? If your grid cells are 0.5 m wide, what's the shortest wave you'd dare to put in the vertex shader?

### 15. Textures, Mipmaps and Filtering

A texture is an image the shader can look things up in, but the lookup is smarter than reading an array. You ask with coordinates from 0 to 1, called **UVs**, and the GPU blends nearby **texels** (texture pixels) for you, in dedicated hardware.

#### Too Close and Too Far

**Magnification** is when one texel covers many screen pixels. **Nearest** filtering picks one, which gives hard squares, just right for pixel art. **Bilinear** blends the four around your point.

**Minification** is the hard case. Far away, one screen pixel covers hundreds of texels, and picking four of them is as good as random. Move the camera a hair and you get four different ones, so the picture sparkles.

![A tiled floor stretching to the horizon, four ways: nearest and bilinear filtering show noisy moiré far away, trilinear mipmaps are calm but blurry, anisotropic filtering is calm and sharp](figures/fig07_filtering.jpg)

*Figure 8. One floor, four sampler settings. Nothing in the shader changed.*

The fix is to do the averaging in advance. A **mipmap** is a stack of smaller copies of the texture: half size, quarter size, down to one texel. The GPU looks at how fast your UVs change from pixel to pixel (those derivatives again) and picks the copy where a texel is about the size of a pixel. The whole stack adds only a third to the memory.

**Trilinear** filtering blends between two levels, so you don't see a line where one takes over. **Anisotropic** filtering handles floors. A distant floor pixel covers a long thin strip of texture, and a square average is too blurry one way or too sharp the other. Anisotropic filtering takes several samples along the strip. Turn it on for anything seen at a slant.

> [!TIP]
> **Always generate mipmaps for textures on 3D surfaces.** They look better *and* they're faster, because neighboring pixels read neighboring texels and the cache stays happy. Skipping them is the most common beginner texture mistake.

#### Settings That Trip People Up

- **Wrap mode:** repeat, mirror, or clamp at the edges. A faint line around a sprite often means repeat is on, and the left edge is blending with the right.
- **sRGB or not:** Section 10's table.
- **Compression:** GPUs read special compressed formats directly. BC on desktops, ASTC and ETC2 on phones. They save memory and bandwidth, and JPEG and PNG don't, because those get unpacked in full before upload.
- **Reading exact texels:** `texelFetch` in GLSL and `textureLoad` in WGSL take integer positions and skip filtering. Use them for data tables and for passes at the same resolution.

#### Choosing the Level Yourself

`textureLod` in GLSL, or `textureSampleLevel` in WGSL, lets you name the mip level. You need it in vertex and compute shaders, where there are no neighbors to compare, and inside branches. It's handy in its own right. A blurry reflection is often a read from a small mip level, and that's half of Section 20.

> **Try It Yourself (5 mins):** A 1024 by 1024 texture is stretched over a floor so that one screen pixel covers 16 by 16 texels. Which mip level (counting the full size as level 0) suits it, and how big is that level? How many levels does the whole stack have?

### 16. Lighting, From Lambert to Blinn-Phong

Lighting a surface means answering one question: of the light arriving here, how much leaves toward the camera? You need three directions, all of length 1, all pointing *away* from the surface:

- **N**, the normal
- **L**, toward the light
- **V**, toward the viewer

And one operation, the dot product, which for unit vectors gives the cosine of the angle between them: 1 when they line up, 0 at a right angle, negative past that.

#### Diffuse: Lambert's Law

Shine a flashlight straight down on a table and you get a small bright circle. Tilt it and the same light spreads over a longer oval, so each spot gets less. The amount is the cosine of the tilt: `max(dot(N, L), 0.0)`. The `max` is there because a surface facing away gets no light, not negative light. Leave it out and your dark side will subtract light from the rest of the scene.

That's **Lambertian** diffuse, and it's how chalk, paper and matte paint behave: equally bright from every viewing angle.

#### Specular: The Shiny Part

Glossy things also have a highlight, which moves when you move. Blinn's trick for finding it is the **half vector**, H, halfway between L and V. If H matches the normal, the surface is angled just right to bounce the light at you. Raise the match to a power to control how tight the highlight is:

```glsl
vec3 blinnPhong(vec3 N, vec3 V, vec3 L, vec3 baseColor, vec3 lightColor, float shininess) {
    vec3 H = normalize(L + V);
    float diffuse = max(dot(N, L), 0.0);
    float highlight = pow(max(dot(N, H), 0.0), shininess) * step(0.0, dot(N, L));
    vec3 ambient = 0.05 * baseColor;                   // stand-in for bounced light
    return ambient + lightColor * (baseColor * diffuse + 0.25 * highlight);
}
```

This is **Blinn-Phong**, and for decades it was how games looked. It's cheap and easy to control. It's still a fine choice for a stylized look, a tiny demo, or a very old phone.

#### What's Wrong With It

Nothing in it is tied to real light. Turn up `shininess` and the highlight gets smaller but not brighter, though a real one would, since the same light is packed into less space. The 0.25 is a guess. The highlight and the diffuse can add up to more light than arrived. An artist who tunes a material at noon finds it looks wrong at sunset. That's what physically based shading fixes, and it's the next two sections.

#### Kinds of Light

- **Directional:** the sun. Same L everywhere, no falloff.
- **Point:** a bulb. L points at it, and brightness falls with the *square* of the distance. Twice as far, a quarter of the light.
- **Spot:** a point light with a cone mask, usually a `smoothstep` between two angles.
- **Area:** windows, tubes, panels. These need special methods, and they're worth it for soft highlights.

True inverse-square falloff never reaches zero, so a light would touch every pixel in the world. Engines fade it out at a chosen radius, which also lets them skip lights that are too far away (Section 33).

> [!NOTE]
> **Normalize after interpolating.** The rasterizer blends normals between corners in a straight line, and the blend of two unit vectors is shorter than 1. Start every lit fragment shader with `N = normalize(N)`. Skip it and big triangles get dim patches in the middle.

> **Try It Yourself (5 mins):** A light is 2 m above a table and a cup is directly under it. Another cup is 2 m to the side of the first. How much light does the second cup's spot on the table get, compared with the first? Remember both distance and angle.

### 17. Microfacets and Fresnel: How Surfaces Really Reflect

**Physically based rendering**, or **PBR**, sounds like a physics degree. It's three ideas. You can say all three in plain words.

#### Idea 1: Everything Is Tiny Mirrors

Zoom in on any surface and it's a landscape of little flat **microfacets**, each a perfect mirror. On polished steel they nearly all face the same way. On concrete they point everywhere. You can't see them one by one, but you can count what fraction face any given direction. **Roughness** is how scattered they are.

For light from L to bounce to V, a facet has to face exactly halfway between them. That's H again, this time with a reason. So the brightness of a highlight depends on how many facets face H. The function that counts them is **D**, the **normal distribution function**, and nearly everybody uses the one called **GGX**:

$$
D = \frac{\alpha^2}{\pi\,\big((N \cdot H)^2(\alpha^2 - 1) + 1\big)^2}, \qquad \alpha = \text{roughness}^2
$$

Squaring the roughness is an artist's trick. It makes the slider feel even from end to end. What makes GGX popular is its long tail. A real highlight has a hot center and a wide faint glow around it, and older formulas cut off too soon.

![Left: the Fresnel curve for plastic, water and a metal, low until about 60 degrees and then climbing to full reflection. Right: GGX curves for three roughness values, from tall and narrow to low and wide](figures/fig08_brdf.svg)

*Figure 9. The two curves behind nearly every modern material. The right-hand axis is logarithmic: the smooth peak is about 50 times the rough one.*

Notice the trade in the right-hand plot. Narrow means tall. A smooth surface sends the same light into a tighter cone, so its highlight is far brighter. Blinn-Phong got that wrong.

#### Idea 2: Facets Hide Each Other

On a rough surface seen from a low angle, some facets are behind others, and some sit in shadow. The **G** term, for geometry, is the fraction that both the light and the viewer can see. It mainly darkens rough surfaces at the edges. Without it, a rough ball would get an odd bright outline.

#### Idea 3: Everything Is a Mirror at a Low Angle

Stand in a lake and look straight down, and you see your feet. Look toward the far shore and you see the sky. The water didn't change. The angle did. That's the **Fresnel effect**, and every material has it, even brick.

**Schlick's approximation** gives it to you in a line. $F_0$ is the reflection when you look straight on:

$$
F = F_0 + (1 - F_0)\,(1 - V \cdot H)^5
$$

For glass and plastic, $F_0$ is about 0.04. At 45 degrees it has barely moved, to 0.042. At 75 degrees it's 0.26. At 85 it's 0.65. That sudden climb near the edge is what makes a rendered object look solid.

#### Metals and Everything Else

The last piece is where the rest of the light goes.

- **Non-metals** (dielectrics) reflect about 4 percent, uncolored. The rest goes in, bounces around, and comes back out colored. That's the diffuse part.
- **Metals** reflect most of the light, *tinted*, and swallow the rest. They have no diffuse at all. Gold's color is the color of its reflection.

So one `metallic` switch decides both things: whether the base color is used for diffuse or for $F_0$. Values in between aren't real materials. They only make sense on the blurry border between, say, paint and bare steel.

> **Try It Yourself (5 mins):** $F_0$ comes from the index of refraction n, by $((n - 1)/(n + 1))^2$. Work it out for water (1.33), glass (1.5) and diamond (2.42). Then use Schlick's formula for water at 80 degrees, where the cosine is 0.174.

### 18. The Full PBR Shader

Now put the three ideas together. The specular part of the light is D times G times F, divided by a factor that comes from converting facet angles into viewing angles:

$$
f_{\text{specular}} = \frac{D\,G\,F}{4\,(N \cdot L)(N \cdot V)}
$$

This is the **Cook-Torrance** model, from 1982. In code, it's common to fold G and the division into one term called visibility, because half of it cancels. Here's the whole thing, from `common.glsl`:

```glsl
float D_GGX(float NoH, float alpha) {
    float a2 = alpha * alpha;
    float d = NoH * NoH * (a2 - 1.0) + 1.0;
    return a2 / (PI * d * d);
}

// Smith visibility, height-correlated: G already divided by 4 NoL NoV.
float V_Smith(float NoV, float NoL, float alpha) {
    float a2 = alpha * alpha;
    float gv = NoL * sqrt(NoV * NoV * (1.0 - a2) + a2);
    float gl = NoV * sqrt(NoL * NoL * (1.0 - a2) + a2);
    return 0.5 / max(gv + gl, 1e-5);
}

vec3 F_Schlick(float VoH, vec3 f0) {
    return f0 + (1.0 - f0) * pow(1.0 - VoH, 5.0);
}

// Light leaving toward V, per unit of light arriving from L, times NoL.
vec3 shadePBR(vec3 N, vec3 V, vec3 L, vec3 baseColor, float metallic, float roughness) {
    vec3 H = normalize(V + L);
    float NoL = max(dot(N, L), 0.0);
    float NoV = max(dot(N, V), 1e-4);
    float NoH = max(dot(N, H), 0.0);
    float VoH = max(dot(V, H), 0.0);
    float alpha = max(roughness * roughness, 0.002);

    vec3 f0 = mix(vec3(0.04), baseColor, metallic);
    vec3 F = F_Schlick(VoH, f0);
    vec3 specular = D_GGX(NoH, alpha) * V_Smith(NoV, NoL, alpha) * F;
    vec3 diffuse = (1.0 - F) * (1.0 - metallic) * baseColor / PI;
    return (diffuse + specular) * NoL;
}
```

Thirty lines, and it's the core of what big engines ship. The rest of their code is special cases: cloth, hair, clear coat, skin.

![Ten spheres in two rows. The top row is blue plastic and the bottom row is copper-colored metal, going from mirror-smooth on the left to fully rough on the right](figures/fig09_spheres.jpg)

*Figure 10. The function above, plus a simple made-up room to reflect. Only two numbers change across the grid.*

#### Energy Conservation, in Plain Words

A surface can't send out more light than it receives, unless it's a lamp. Three lines keep the promise:

- `(1.0 - F)` on the diffuse: light that bounced off the top can't also go inside.
- D gets lower as it gets wider. If you add up the facets, weighted by how much of the surface they cover, the total is exactly 1 at any roughness. The guide's `check_math.py` confirms it numerically.
- The `/ PI` on the diffuse. A matte surface scatters light over a whole half-sphere, and summing that up gives a factor of $\pi$.

That last one causes endless arguments. If your scene looks about three times too dark after you switch to PBR, it's because your old lights had the $\pi$ baked in. Many engines define light strength so that it cancels. Pick one convention. The lighthouse code multiplies its sun by `PI` for this reason.

#### The Furnace Test

Here's a lovely way to check a material. Put a perfectly white, fully reflective object in a perfectly white room. If your math is right, it should be invisible, because it sends back exactly what arrives. If you can see it, you're losing or inventing light.

This shader fails, slightly, on purpose. For a white metal seen at an angle where `NoV` is 0.7, the calculation gives:

| Roughness | 0.1 | 0.3 | 0.5 | 0.8 | 1.0 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Light returned | 100% | 98% | 88% | 58% | 38% |

Where did it go? On a rough surface, light bounces between facets several times before it escapes. Our G term throws away anything blocked after its first bounce. That's why rough metals look a little too dark. Big engines add a **multiple-scattering** correction. You can leave it out for years and never notice, but now you know what the word means.

> [!TIP]
> **Sane inputs make sane pictures.** Keep non-metal base colors between about 0.03 (coal) and 0.8 (fresh snow) in linear light. Keep metallic at 0 or 1. Make most of the visual interest in the *roughness* map. Fingerprints and worn edges are roughness changes far more often than color changes.

> **Try It Yourself (10 mins):** Look straight at a smooth plastic ball with the light right behind your head, so N, V, L and H all match. With roughness 0.3, compute D, the visibility term, F and the final specular value by hand. Then repeat for roughness 0.6. How much dimmer is the center of the highlight?

### 19. Normal Mapping

A brick wall has thousands of tiny bumps. Modeling them as triangles would be absurd. But lighting only cares about the normal, so what if we leave the wall flat and lie about which way it faces? That's **normal mapping**, and it's the best bargain in real-time graphics.

A **normal map** is a texture where each texel stores a direction. Red is how far it leans along the texture's u direction, green along v, and blue how far it points straight out. Since most of the surface points straight out, normal maps look pale blue. The 0-to-1 colors stand for -1 to 1, so you decode with `n * 2.0 - 1.0`.

#### Which Way Is "Along u"?

The map says "lean a bit to the right," but right in *texture* terms. You need three axes at each point: the **tangent** (along +u), the **bitangent** (along +v), and the normal. *3D Math* works out the matrix (its Section 26). Normally the tangents come with the mesh.

There's another way that needs no extra mesh data. The derivatives of position and UV across a pixel already tell you which way u runs in the world. The planks in Figure 11 use that. They also use a *formula* for the height, so there's no texture at all:

```wgsl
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
```

Read the last lines slowly. The slope says how steeply the height rises along u and v. The normal leans *away* from the uphill side, hence the minus signs, the same as the waves in Section 14.

![Left: a plain brown crate with flat faces. Right: the same crate with planks, gaps and wood grain, though its shape hasn't changed](figures/fig10_planks.jpg)

*Figure 11. Both crates are the same twelve triangles. Look at the outline: it's still perfectly straight.*

#### What It Can't Do

The silhouette stays flat, bumps don't cover each other, and they cast no shadows. Up close and at a low angle, the trick falls apart. **Parallax mapping** goes a step further by marching a short ray through the height map, and real displacement goes all the way.

#### Three Classic Bugs

- **Bumps look like dents.** The green channel is flipped. Some tools treat +v as up and some as down. Negate `n.y`.
- **Lighting is subtly wrong everywhere.** The map was loaded as sRGB. It's data, not color.
- **Distant shiny surfaces sparkle.** When mipmaps average many different normals, the result gets shorter, and normalizing it hides the fact that the surface was bumpy. The right answer is to make the far-away surface rougher. Some engines measure that shrinkage and do it for you.

> **Try It Yourself (5 mins):** A normal map texel reads (0.75, 0.5, 0.93). Decode it, and say which way the surface leans. Then decode (0.5, 0.5, 1.0). What would an 8-bit texture store for that one, and is it exactly straight?

### 20. Image-Based Lighting

So far every light has been a point or a direction. In the real world, light comes from everywhere: the sky, the wall, the floor. A chrome ball lit by one lamp looks like a black ball with a white dot, because it has nothing to reflect. **Image-based lighting**, or **IBL**, uses a picture of the surroundings as the light.

The picture is an **environment map**: a view in every direction, usually stored as a **cube map**, six square images forming the inside of a box. Capture it in HDR, or bright windows will be no brighter than paper.

#### The Expensive Truth and the Cheap Trick

In principle, for every pixel, you'd add up light from every direction in the picture, weighted by the material. That's thousands of texture reads. So you do the adding ahead of time, and split it in two:

**Diffuse** light changes slowly. A matte surface facing up receives a cosine-weighted average of the whole upper half of the world. Bake that average for every direction into a tiny cube map, called an **irradiance map**. It can be 32 pixels on a side, or just nine numbers per color channel in a form called **spherical harmonics**.

**Specular** light depends on roughness. A mirror sees the sharp picture. A rough surface sees a blurry one. So you store blurrier versions in the mipmap levels, and read `roughness * maxLevel`. The other half, how much the surface reflects at this angle and roughness, goes in a small 2D lookup table. This is called the **split-sum approximation**, introduced by Epic for Unreal Engine 4 in 2013.

In the shader, all that work turns into a few lines. Here's the shape of it, with a cheap formula in place of the lookup table:

```glsl
uniform samplerCube u_irradiance;    // blurred completely
uniform samplerCube u_reflections;   // blurrier in each mip level
uniform float u_maxLevel;

vec3 ambientPBR(vec3 N, vec3 V, vec3 baseColor, float metallic, float roughness, float ao) {
    vec3 f0 = mix(vec3(0.04), baseColor, metallic);
    float NoV = max(dot(N, V), 0.0);
    vec3 F = f0 + (max(vec3(1.0 - roughness), f0) - f0) * pow(1.0 - NoV, 5.0);
    vec3 diffuse = (1.0 - F) * (1.0 - metallic) * baseColor * texture(u_irradiance, N).rgb;
    vec3 specular = F * textureLod(u_reflections, reflect(-V, N), roughness * u_maxLevel).rgb;
    return (diffuse + specular) * ao;
}
```

The spheres in Figure 10 use the same structure, with a function called `studio` in place of the textures.

#### Local Trouble

One environment map describes the light at *one spot*. Walk from a sunny street into a cellar and the reflections are wrong. Games place **reflection probes** around the level and blend between them. Many add **screen-space reflections**, which march through the current frame's depth buffer to find what a floor should reflect. They're sharp and convincing until the thing being reflected leaves the screen. Ray tracing (Section 34) does it properly.

#### Ambient Occlusion

Corners are darker because less of the sky can reach them. **Ambient occlusion** is a 0-to-1 number for how open a spot is. You can bake it into a texture, or estimate it each frame from the depth buffer, which is **SSAO**. Apply it to ambient light only. Direct light already has shadows, and darkening it twice makes everything look sooty.

> [!TIP]
> **If you add only one thing to a flat-looking scene, add this.** Even a two-color gradient, warm from below and cool from above, does more for a render than a second and third lamp. That's exactly what the lighthouse in Part 4 uses.

> **Try It Yourself (5 mins):** Your reflection cube map has 8 mip levels, numbered 0 to 7. Which level would you read for roughness 0, 0.5 and 1? Why would it be a mistake to let the GPU choose the level automatically here?

### 21. Shadow Maps

A point is in shadow if something is between it and the light. **Shadow mapping** answers that with a neat reversal: pretend the light is a camera and take its picture. Anything the light can see is lit. Anything it can't is in shadow.

It takes two passes:

1. Draw the scene from the light's point of view, storing only depth. That texture is the **shadow map**.
2. Draw the scene normally. For each pixel, work out where it lands in the light's picture and how far it is from the light. If the map recorded something closer, you're in shadow.

```wgsl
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
```

The special **comparison sampler** does the test for you and returns 1 for lit, 0 for shadow, already blended between neighboring texels.

![A dock scene with crates and balls, four times: striped with shadow acne, with shadows detached from their objects, with jagged shadow edges, and with soft clean shadows](figures/fig11_shadows.jpg)

*Figure 12. The same scene with different shadow settings, rendered by `dock.wgsl`.*

#### Acne and Peter Panning

The first panel is what everybody sees on their first try. The shadow map is a grid of finite squares, and each stores one depth. On a slanted surface, half of each square is slightly nearer the light than the stored value and half is slightly farther. So the surface shadows itself, in stripes. That's **shadow acne**.

The cure is **bias**: pretend each point is a little closer to the light than it is. Too much, though, and shadows come loose from the objects casting them. That's called **peter panning**, after the boy who lost his.

The best simple recipe is to push the point along its *normal* by a few shadow texels, plus a very small constant bias. In this scene the light covers 12 m with 1,024 texels, so a texel is about 1.2 cm, and the shader pushes by 5 cm. Work out your own texel size first. Guessing bias values blind is miserable.

#### Soft Edges

A single test gives a jagged edge. Never blur the shadow map itself, because averaging depths gives you a depth where nothing exists. Compare first, then average the answers. That's **percentage-closer filtering**, or **PCF**, the double loop above.

Real shadows are sharp where an object touches the ground and softer farther away. **PCSS** imitates that by measuring how far away the blocker is and widening the filter to match.

#### Big Worlds: Cascades

One shadow map stretched over a kilometer gives each texel the size of a dinner table. **Cascaded shadow maps** split the camera's view into three or four slices by distance and give each its own map. Nearby you get fine detail, far away you get enough. Two tips: blend across the seams, and snap each map's position to whole texels as the camera moves, or your shadow edges will crawl.

> **Try It Yourself (10 mins):** A sun shadow map is 2,048 texels wide and covers 60 m. How big is a texel? What normal bias would you try first? If you split the range so the nearest cascade covers 10 m, how much sharper are the near shadows?

### 22. Transparency and Blending

Opaque things are easy: draw in any order and the depth test sorts it out. Glass, smoke and leaves break the system, because now you need *several* surfaces per pixel, in the right order.

#### Blending

The blend stage combines your shader's output with what's already in the render target. The usual setting is "over":

$$
\text{result} = \text{source} \times \alpha + \text{behind} \times (1 - \alpha)
$$

There's a better way to store it. Multiply the color by alpha *before* blending. This is **premultiplied alpha**, and the formula becomes `source + behind * (1 - alpha)`. It looks like a small change, but it fixes real bugs:

- **No dark fringes.** Transparent texels often have black hidden in their color. Ordinary filtering blends that black in at the edges. Premultiplied, it's already zero.
- **Glow and solid in one mode.** With alpha 0 and a bright color, the result purely adds, like a flame. With alpha 1 it covers. A single particle system can fade from fire into smoke.

```glsl
vec4 over(vec4 front, vec4 behind) {                   // both premultiplied
    return front + behind * (1.0 - front.a);
}
```

Do it in linear light, like everything else. An sRGB render target takes care of that.

#### Order

"Over" gives a different answer if you swap the layers. So the standard recipe is:

1. Draw everything opaque, with depth writes on.
2. Sort transparent things from far to near.
3. Draw them in that order, testing depth but **not writing it**.

Sorting whole objects is imperfect. Two crossing panes, or one bottle with a front and a back, have no correct order. Draw the back faces first and then the front faces, split the mesh, or live with it. **Order-independent transparency** methods exist, and they cost memory, time or accuracy.

#### Leaves and Fences: Alpha Testing

A leaf doesn't need blending. Each pixel is either leaf or not, so throw away the ones that aren't: `if (alpha < 0.5) discard;`. Now it's opaque, it writes depth, and there's nothing to sort.

The price is hard edges and a performance cost, because the GPU can't be sure about depth until your shader has run. For softer edges, **alpha to coverage** turns alpha into how many of a pixel's anti-aliasing samples are covered.

#### Refraction

Glass also bends what's behind it. The usual cheat: copy the opaque scene to a texture, then sample it at an offset based on the glass's normal. Scale the offset down with distance, and use a blurrier mip level for frosted glass. It's completely fake, and people rarely notice.

> **Try It Yourself (5 mins):** Behind is pure white, (1, 1, 1). Put 50 percent gray-black smoke over it (color 0, alpha 0.5), then a 25 percent orange flame (color (1, 0.4, 0), alpha 0.25). Compute the result with the smoke behind the flame, then with the flame behind the smoke. How different are they?

## Part 4: The Gull Point Lighthouse

### 23. The Brief, the Plan and the Camera

Time to build something. Here's the brief, as a friend might give it to you:

> "I want a quiet picture of a lighthouse on a rock, at dusk, with fog coming in. The lamp should glow. It should feel like the last light of the day."

It's an invented place called Gull Point, and there are no meshes, no textures and no image files. The whole scene is one fragment shader of about 300 lines, plus three short ones for the finishing passes. Why do it this way? Everything's in one place. You can read the entire scene top to bottom, change a number, and see what happens.

#### Plan in Stages You Can See

The biggest mistake in a project like this is writing 300 lines and then pressing go. You get a black screen, and 300 suspects. Instead, plan stages that each produce a picture you can check.

![Six renders of the lighthouse: a flat silhouette, a gray shaded model, a lit and painted version, one with sky and sea, one with fog and a light beam, and the finished picture with glow](figures/fig13_stages.jpg)

*Figure 13. The six stages, all rendered by the same file with a different `STAGE` number.*

| Stage | Adds | What it proves |
| :--- | :--- | :--- |
| 1 | Hit or miss | Camera and shapes are right |
| 2 | Normals, one plain light | Surfaces are smooth and face outward |
| 3 | Materials, shadow, occlusion | The light works |
| 4 | Sky and sea | The mood works |
| 5 | Fog and the beam | Depth |
| 6 | Bloom, vignette | Finish |

The switch is a **preprocessor** constant. `#if STAGE >= 5` includes the fog code or leaves it out *before* compiling, so an early stage costs nothing for code it doesn't use. Engines use the same idea to turn one shader into many versions, called **variants** or permutations. (They also suffer from it. Ten on-off switches make 1,024 variants to compile.)

Open the viewer, choose `lighthouse`, and drag the Stage slider as you read.

#### Pick Units and Stick to Them

One unit is one meter. The tower is 18 m tall, the lamp sits 23.2 m above the sea, and the camera floats 49 m away and 5 m up, about the height of a boat's deck. Real units let you use real knowledge. You know how big a door is, and how far you can see in light fog.

#### The Camera

In a pixel shader, a camera is two vectors per pixel: a **ray origin** `ro`, where the eye is, and a **ray direction** `rd`, where this pixel looks.

```glsl
vec3 cameraRay(vec2 uv, vec3 ro, vec3 target, float zoom) {
    vec3 forward = normalize(target - ro);
    vec3 right = normalize(cross(forward, vec3(0.0, 1.0, 0.0)));
    vec3 up = cross(right, forward);
    return normalize(uv.x * right + uv.y * up + zoom * forward);
}
```

Here `uv` is the centered coordinate from Section 5. A larger `zoom` pushes the imaginary film away from the eye, which narrows the view. The lighthouse uses 2.1, which works out to a vertical field of view of about 51 degrees. That's roughly a normal lens, wide enough for sky and calm enough not to distort the tower.

> **Try It Yourself (5 mins):** Show that a zoom of 2.1 gives about 51 degrees from top to bottom. (`uv.y` runs from -1 to 1.) What zoom would give 90 degrees? Then find the `ro` line in `lighthouse.frag`, move the camera down to 1.5 m, and see how the mood changes.

### 24. Ray Marching the Silhouette

We have a ray and a scene described by a distance function. How do we find where they meet? With **sphere tracing**, the most satisfying algorithm in graphics.

Ask the distance function how far the nearest surface is. Say it's 3 m. You don't know in which direction, but you know there's *nothing* within 3 m. So you can safely walk 3 m along your ray. Ask again. Walk that far. As you near a surface the steps get tiny, and when they're small enough, you've arrived.

![Left: a ray advancing in circles that shrink as it passes one obstacle and stops at the next. Right: the lighthouse scene colored by number of steps, brightest around the edges of the rock](figures/fig12_march.jpg)

*Figure 14. Left: each circle is the safe distance at that point. Right: where the steps go. Brighter means more steps.*

```glsl
float march(vec3 ro, vec3 rd, float tMax, int steps, out int material) {
    float t = 0.05;
    for (int i = 0; i < steps; i++) {
        float d = mapScene(ro + rd * t, material);
        if (d < 0.0008 * t) return t;                    // about a pixel wide
        t += d;
        if (t > tMax) break;
    }
    material = 0;
    return -1.0;
}
```

The stopping distance grows with `t`. Something 100 m away doesn't need millimeter accuracy when a pixel there covers several centimeters.

The picture on the right shows the cost. Flat sky and direct hits are cheap. The bright rim is where rays *just miss* the rock. They creep along beside it, taking dozens of tiny steps, and then get away. On average a pixel takes 22 steps, and the worst takes 141.

#### Stage 1: The Blockout

`mapScene` returns the distance to the nearest thing, and which material it is. Start with three crude shapes: a stretched sphere for the rock, a tapered cylinder for the tower, a box for the house. At stage 1 the shader prints white for a hit and dark for a miss.

It's an ugly picture, and it's the most important one. Is the tower too fat? Is the rock too low? Fix the composition while it's still a silhouette. If a scene doesn't read in two tones, no amount of lighting will save it.

#### The Rock, and a Necessary Lie

The rock is three round shapes melted together with `smin`, roughened with noise:

```glsl
float sdRocks(vec3 p) {
    float d = length((p - vec3(0.0, -1.5, 0.0)) / vec3(15.0, 5.2, 11.0)) - 1.0;
    d *= 5.2;
    d = smin(d, sdSphere(p - vec3(11.0, -2.2, 6.0), 4.6), 3.0);
    d = smin(d, sdSphere(p - vec3(-13.0, -2.6, 4.0), 4.2), 3.0);
    if (d < 2.0) {                                       // detail only up close
        d += 1.1 * fbm(p.xz * 0.35 + p.y * 0.3, 4);
        d += 0.25 * abs(gradientNoise(p.xy * 1.3 + p.z));
    }
    return d * 0.6;                                      // see Section 24
}
```

Two things there deserve a word. The first two lines stretch a sphere into an ellipsoid by dividing space. That changes distances, so the result is multiplied by the *smallest* of the three radii. It underestimates in the other directions, which is safe.

Then there's `* 0.6`. Adding noise to a distance breaks the promise that nothing is closer than `d`. The bumps might be. So we tell the marcher a smaller number, and it takes shorter, safer steps. How much smaller? I didn't have to guess, because it can be measured: march the scene once with a tiny tolerance and thousands of steps, then count the pixels where the fast version overshoots by more than 10 cm.

| Factor | Pixels that overshoot (of 70,695) | Average steps |
| :--- | ---: | ---: |
| 1.0 | 32 | 15 |
| 0.8 | 0 | 17 |
| 0.6 | 0 | 22 |
| 0.4 | 0 | 32 |

From this camera 0.8 would do. The shader keeps 0.6 as a margin for other viewpoints and for shadow rays. When you see holes, specks or torn edges in a ray-marched surface, this factor is the first thing to lower.

> **Try It Yourself (10 mins):** A ray starts at (0, 0) and travels along +x. There's one circle of radius 1 centered at (5, 0). List each position until you're within 0.01. Now move the circle to (5, 1.05), so the ray barely misses, and do the first four steps. What do you notice?

### 25. Modeling With Distance, and Finding Normals

#### The Tower

Real lighthouses taper, which makes them steadier in wind and waves. A tapered cylinder is a cylinder whose radius depends on height:

```glsl
float sdTaper(vec3 p, float r0, float r1, float h) {
    float t = clamp(p.y / h, 0.0, 1.0);
    float side = length(p.xz) - mix(r0, r1, t);
    float slant = h / sqrt(h * h + (r0 - r1) * (r0 - r1));
    return max(side * slant, max(-p.y, p.y - h));
}
```

`side` is measured horizontally, but the wall leans, so the true distance is a bit shorter. `slant` corrects for that. (It's the cosine of the lean angle. For the tower it's 0.999, so it hardly matters. For the pointed roof it's 0.67, and it matters a lot.)

#### Repeat for Free

The lamp room has eight vertical bars. We model *one* and fold space around the axis, the same `fract` idea as Section 6 but in angle:

```glsl
float lampBars(vec3 p) {
    float angle = atan(p.z, p.x);
    float bay = PI / 4.0;                                // eight window bars
    float a = mod(angle + 0.5 * bay, bay) - 0.5 * bay;
    vec2 bar = length(p.xz) * vec2(cos(a), sin(a)) - vec2(1.5, 0.0);
    return max(length(bar) - 0.09, abs(p.y) - 1.7);
}
```

Eight bars for the price of one. Change the 4.0 to 100.0 and you'd have two hundred, for the same price. This is the superpower of distance functions, and meshes have nothing like it.

#### The House

A box for the walls. The roof is two slopes, which `abs(q.z)` turns into one. A small box makes the chimney. Then `min` joins them. It takes six lines, and it's in the file as `sdHouse`.

#### Stage 2: Where Does It Face?

There's no mesh, so nobody hands us normals. But the distance function knows. If you step a little in the direction where distance grows fastest, you're moving straight away from the surface. That direction *is* the normal. It's the **gradient**, and you can measure it with a few extra samples:

```glsl
vec3 sceneNormal(vec3 p, float t) {
    float e = 0.001 * max(t, 1.0);
    vec2 k = vec2(1.0, -1.0);                            // four taps, not six
    return normalize(k.xyy * mapScene(p + k.xyy * e) + k.yyx * mapScene(p + k.yyx * e) +
                     k.yxy * mapScene(p + k.yxy * e) + k.xxx * mapScene(p + k.xxx * e));
}
```

The obvious way takes six samples, one each way along x, y and z. Four, placed at the corners of a tetrahedron, give the same answer for less.

The size of `e` matters. Too small, and rounding errors speckle the surface. Too large, and edges look melted. Growing it with distance works for the same reason as the marcher's tolerance: detail smaller than a pixel only turns into sparkle.

Stage 2 lights the scene with one plain Lambert light and no color. Look for three things: smooth shading on the tower, crisp edges on the house, and nothing black that should face the light. Black patches usually mean a normal is pointing inward, or that rays have overshot.

> [!TIP]
> **Show the normal as a color when in doubt:** `return n * 0.5 + 0.5;`. Surfaces facing right look reddish, up looks greenish, toward the camera bluish. If you can't rely on telling those hues apart, show one component at a time as gray: `vec3(n.y * 0.5 + 0.5)`. Bright means up.

> **Try It Yourself (10 mins):** Add a small dinghy pulled up on the rock, or a flagpole, or a second chimney. Add its distance to `mapScene` with a material you already have. Check it at stage 1 first, then at stage 2.

### 26. Materials, Shadows and Occlusion

Stage 3 makes it a place.

#### Choosing Materials

`mapScene` told us what we hit. The function `surface` turns that into the inputs for Section 18's PBR function: base color, metallic, roughness.

- **The tower** has bands of white and deep blue. Bright against dark, so they read at any distance and to every kind of eye. A little stretched noise, `fbm(vec2(angle * 6.0, height * 0.5))`, makes faint vertical streaks, as if rain had been at the paint for years.
- **The rock** is dark, with lighter patches. Near the waterline it gets darker and *smoother*. That's what wet means: water fills in the roughness, so less light scatters and more of it bounces like a mirror. One `smoothstep` on the height does it.
- **The metal** gallery is dark, half-rough painted iron. I set `metallic` to 0.6. It's a cheat, since real materials are 0 or 1, and it stands in for chipped paint over iron.
- **The glass** skips all of it and returns a bright warm color, (9.0, 6.6, 3.6). It's a light, not a surface.

#### The Key Light

At dusk, the sun is at the horizon. Its light is warm because it has crossed so much air, and it comes in nearly flat, only 8 degrees up here. The other light is the whole sky above: dim, blue, and from everywhere. Warm key, cool fill. That pairing carries most of the mood, and it takes three lines:

```glsl
vec3 duskLight(vec3 p, vec3 n, vec3 rd, vec3 base, float metallic, float rough, float t) {
    vec3 col = shadePBR(n, -rd, SUN_DIR, base, metallic, rough)
             * PI * SUN_COLOR * softShadow(p + n * 0.02 * max(1.0, 0.05 * t), SUN_DIR);
    vec3 ambient = mix(vec3(0.05, 0.05, 0.07), vec3(0.17, 0.22, 0.38), 0.5 + 0.5 * n.y);
    return col + ambient * base * occlusion(p, n);
}
```

Notice that the ambient color comes from which way the surface faces. It's blue from above and dim gray from below. It's the simplest image-based lighting there is: an environment map with two colors.

#### Soft Shadows From One Ray

To see whether the sun reaches a point, march from that point toward the sun. If you hit something, it's in shadow. With a distance field you get a bonus. Along the way, you know how *close* you came to hitting something. A near miss means part of the sun is covered, so the shadow is soft there:

```glsl
float softShadow(vec3 p, vec3 l) {
    float lit = 1.0;
    float t = 0.1;
    for (int i = 0; i < 40; i++) {
        float d = mapScene(p + l * t);
        lit = min(lit, 0.5 + 0.5 * d / (0.06 * t));      // how close did we pass?
        if (lit <= 0.0 || t > 60.0) break;
        t += clamp(d, 0.08, 4.0);
    }
    lit = max(lit, 0.0);
    return lit * lit * (3.0 - 2.0 * lit);
}
```

Dividing by `t` makes the shadow softer the farther it falls from whatever casts it, as in life. The 0.06 sets how wide the light is. The real sun would be about 0.005. A larger value suits hazy air.

The ray starts slightly off the surface, along the normal. Start it exactly on the surface and it hits immediately. That's shadow acne again, by a different road.

#### Occlusion

For ambient occlusion, take five steps straight out from the surface. At each one, compare how far you've gone with how far the nearest thing is. In the open, the two match. In a crevice, the walls are closer than you've traveled, and the shortfall tells you how closed-in the spot is.

This gives the dark creases in the rock and the soft line where the house meets the ground. Without it, objects look pasted on.

#### The Little Lights

The two windows are painted in `shade` by position: if you're on the front wall, and inside one of two rectangles, and not on a crossbar, add warm light. The lamp also spills a little light on everything nearby, with inverse-square falloff.

Those windows are the smallest thing in the picture and do the most work. They say somebody's home.

> **Try It Yourself (10 mins):** At stage 3, change `SUN_DIR` so the sun is 40 degrees up, and make `SUN_COLOR` nearly white. Then try a moonlit version: a dim blue sun and almost no ambient. How few numbers does it take to change the time of day?

### 27. Sky and Sea

#### A Sky From Three Colors

A dusk sky is brightest and warmest at the horizon near the sun, cooler at the horizon opposite, and dark blue overhead. That's three colors and two blends:

```glsl
vec3 duskSky(vec3 rd) {
    float up = max(rd.y, 0.0);
    float toward = 0.5 + 0.5 * dot(normalize(rd.xz + 1e-4), normalize(SUN_DIR.xz));
    vec3 zenith = vec3(0.020, 0.045, 0.13);
    vec3 horizon = mix(vec3(0.10, 0.13, 0.24), vec3(1.05, 0.42, 0.17), toward * toward);
    return mix(horizon, zenith, 1.0 - exp(-5.0 * up));
}
```

`toward` is 1 when you face the sun's side and 0 when you face away. The `exp` makes the glow hug the horizon and fade quickly at first, then slowly, which is how thickness of air actually behaves. Look straight up and you see through a few kilometers of air. Look at the horizon and it's hundreds.

Clouds are fBm on an imaginary flat ceiling. Dividing `rd.xz` by `rd.y` finds where your line of sight meets the ceiling, and that gives you perspective without any extra work: clouds shrink and crowd together toward the horizon. The added 0.12 stops them from squeezing to infinity.

A real sky takes scattering physics. For a still, moody picture you don't need it. If you want a sun that moves through a full day, look up *atmospheric scattering* and precomputed sky models.

#### The Sea Is a Plane

Marching the sea would be slow and pointless. It's flat, so solve it: a ray from height `ro.y` going down at `rd.y` reaches zero after `-ro.y / rd.y`. That's one division. Mixing exact intersections with marched shapes is a big saving, and you should look for the chance every time.

The waves are only in the normal. The function `seaNormal` takes the slope of some drifting fBm and tilts the normal by it, less and less with distance. That fading is anti-aliasing. Far out, each pixel covers many waves, and full-strength normals would turn the horizon into static.

#### Water Is Mostly Fresnel

Water has almost no color of its own here. It's a dark mirror. Section 17's formula decides how good a mirror:

```glsl
vec3 waterColor(vec3 rd, vec3 n, vec3 mirrored) {
    float fresnel = 0.02 + 0.98 * pow(1.0 - max(dot(n, -rd), 0.0), 5.0);
    vec3 water = vec3(0.006, 0.022, 0.032);
    return mix(water, mirrored, fresnel);
}
```

Near your feet you look down and see dark water. Toward the horizon you see sky. The shader gets that transition from one line of physics, and it's the difference between "sea" and "blue floor."

`mirrored` is a second march, from the water along `reflect(rd, n)`. If it hits the tower, we shade it. If it doesn't, we use the sky. It gets only 48 steps and stops at 80 m, because the waves break the reflection up and nobody can check. The warm glitter under the lamp comes out of this by itself. Nobody placed it.

One guard: a tilted wave can send a reflected ray down into the sea. `r.y = abs(r.y)` flips it back up. In real life that ray would hit another wave and probably bounce up too.

> [!NOTE]
> **Always cheat where the eye isn't looking.** Look for the thing in your scene that costs the most and matters the least. Halve its quality, and see whether you can tell. Then halve it again.

> **Try It Yourself (5 mins):** From a camera 5 m up, how far away is the water you see when looking down 45 degrees? At 5 degrees? At 1 degree? Use those to explain why the far sea needs flatter normals.

### 28. Fog and the Beam

Fog is what turns stage 4's clean postcard into the picture in the brief. It has two jobs: hide the distance, and catch the light.

#### Fog Is Multiplication, Repeated

Each meter of fog lets through a fixed fraction of the light. After one meter you have 99 percent, after two, 99 percent of that. Repeated multiplication is an exponential, so the light that survives a distance $t$ is $e^{-\sigma t}$, where $\sigma$ is the density. It's called **Beer's law**. What's lost is replaced by the color of the fog itself:

```glsl
vec3 addFog(vec3 color, vec3 fogColor, float density, float t) {
    float survives = exp(-density * t);
    return mix(fogColor, color, survives);
}
```

#### Fog That Lies Low

Sea fog is thicker at the water and thins out with height. If density falls off as $e^{-fy}$, then adding it up along a slanted ray has an exact answer. You don't need to march:

$$
\text{depth} = \sigma\, e^{-f y_0}\; \frac{1 - e^{-f\, r_y t}}{f\, r_y}
$$

Here $y_0$ is the eye's height and $r_y$ is the ray's upward slope. For a level ray, the fraction becomes 0/0, and the right value is just $t$. The shader checks for that case:

```glsl
float fogAmount(vec3 ro, vec3 rd, float t) {
    const float density = 0.0075, falloff = 0.075;
    float k = falloff * rd.y;
    float path = abs(k) < 1e-4 ? t : (1.0 - exp(-k * t)) / k;
    return 1.0 - exp(-density * exp(-falloff * ro.y) * path);
}
```

At the tower, 49 m away, about 22 percent of what you see is fog. At 300 m, it's 79 percent. The sea fades out and the horizon goes soft. The formula was checked against brute-force integration in `check_math.py`, because a sign error here gives you fog that looks *nearly* right.

What color is fog? The color of the light around it. The shader takes the sky color just above the horizon in the same direction, slightly dimmed. So the fog glows orange toward the sun and goes blue-gray away from it. A single fog color for the whole screen is the usual reason fog looks fake.

Look at what happened to the tower's bands between stages 4 and 5 in Figure 13. The deep blue has turned into a soft plum. That's right. Fog lifts dark colors much more than light ones, and artists have used that to show distance for centuries.

#### The Beam

A beam of light is invisible in clear air. You see it because fog scatters some of it toward you. That has no neat formula here, so we march: 48 steps along the view ray, adding up how much light is at each.

```glsl
vec3 beamLight(vec3 ro, vec3 rd, float tMax) {
    const int STEPS = 48;
    float tEnd = min(tMax, 130.0);
    float dt = tEnd / float(STEPS);
    float t = dt * fract(ign(gl_FragCoord.xy) + 0.618034 * float(u_frame % 64));
    vec3 dir = beamDir();                                // jittered start: see Section 28
    float sum = 0.0;
    for (int i = 0; i < STEPS; i++) {
        vec3 q = ro + rd * t - LAMP;
        float along = abs(dot(q, dir));                  // both ends of the lamp
        float across = length(q - dir * dot(q, dir));
        float width = 0.45 + 0.045 * along;
        float core = exp(-2.0 * across * across / (width * width)) / (width * width);
        sum += core * exp(-0.012 * along) * dt;
        t += dt;
    }
    return 0.10 * sum * vec3(1.0, 0.80, 0.50);
}
```

At each point, split the offset from the lamp into *along* the beam and *across* it. Brightness is a soft bell shape across. It widens with distance, and dividing by width squared keeps the total light the same as it spreads. That's the same energy bookkeeping as Section 18.

The step is 2.7 m and the beam is about a meter wide near the lamp, so many rays would step right over it. You'd see separate slices. The jitter on the first line starts each pixel at a different offset, and changes it every frame. Slices turn into grain, and averaging frames makes the grain vanish. It's Section 13's trick, one dimension up.

#### How Fast Should It Turn?

Real lights each have their own rhythm. This one turns once in 12 seconds, with two beams, so one sweeps past every 6 seconds. That's a slow swell and nowhere near a flash. It was a deliberate choice, and Section 38 explains why.

> **Try It Yourself (10 mins):** With uniform density 0.0075, how far can you see before half the light is gone? Which density puts that point at 30 m? Then try it: raise `density` in the shader and find the value where the house just disappears but the lamp still shows.

### 29. The Finishing Passes

Everything so far went into one floating-point texture of real light values. In this scene the lamp reaches about 8, and only about 0.4 percent of the pixels are above 1. That small fraction is where the last bit of magic comes from. Now three small shaders turn light into a photograph.

```mermaid
flowchart LR
    A["lighthouse.frag: linear light, 16-bit float"] --> B["bright.frag: keep what's above 1, half size"]
    B --> C["blur.frag: horizontal"]
    C --> D["blur.frag: vertical"]
    A --> E["composite.frag"]
    D --> E
    E --> F["Screen, 8-bit sRGB"]
```

*Figure 15. Five passes. Each box draws one full-screen triangle and reads the textures that point into it.*

#### Bloom

In a real camera, and in your eye, very bright light scatters and leaks into its surroundings. Screens can't show true brightness, so we paint the *leak*, and your brain fills in the rest. That's **bloom**.

First, keep only the bright parts:

```glsl
#version 300 es
precision highp float;
uniform sampler2D u_source;
uniform vec2 u_resolution;   // of this (smaller) target
uniform float u_threshold;
out vec4 fragColor;

void main() {
    vec3 c = texture(u_source, gl_FragCoord.xy / u_resolution).rgb;
    c = min(c, vec3(50.0));                       // one hot pixel can't take over
    float peak = max(c.r, max(c.g, c.b));
    float keep = max(peak - u_threshold, 0.0) / max(peak, 1e-4);
    fragColor = vec4(c * keep, 1.0);
}
```

Then blur. A blur over a 61 by 61 pixel square takes 3,721 reads per pixel. But a Gaussian blur can be split. Blur horizontally, then blur *that* vertically, and you get exactly the same result for 61 + 61 = 122 reads. This is a **separable** filter, and it's one of the best deals in image processing. Working at half resolution cuts the cost by four again, and a blurry picture doesn't miss the pixels.

Finally, add a little of the blurred light back. In this project that's 0.4 times. When people notice your bloom, you've used too much.

#### The Composite

```glsl
void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    vec3 c = texture(u_scene, uv).rgb;
    c += u_bloomAmount * texture(u_bloom, uv).rgb;
    vec2 d = uv - 0.5;
    c *= 1.0 - u_vignette * dot(d, d);
    c = toneMapReinhard(c * u_exposure, 4.0);
    c = linearToSrgb(clamp(c, 0.0, 1.0));
    c += (ign(gl_FragCoord.xy) - 0.5) / 255.0;    // hide 8-bit banding
    fragColor = vec4(c, 1.0);
}
```

Every line is a section you've already read. Bloom, in linear light. A **vignette**, which darkens the corners a little to hold your eye in the middle. Exposure at 1.9. The tone map, with white at 4. Encode. Dither.

The order isn't up for debate. Move the bloom after the tone map and the lamp stops glowing. Move the dither before the encode and the noise is the wrong size.

![The finished picture: a blue and white banded lighthouse on a dark rock at dusk, with a glowing lamp, two beams in the fog, a house with two lit windows, and an orange to violet sky over a rippling sea](figures/fig14_lighthouse.jpg)

*Figure 16. Gull Point. One pixel shader, three finishing shaders, no image files.*

> **Try It Yourself (10 mins):** In `composite.frag`, swap the tone map for a plain clamp and look at the lamp and the orange sky. Then put it back, and try the exposure at 1.0 and at 4.0. Which parts of the picture change most?

### 30. Smoothing, Speed and a Look Back

#### Edges

Zoom in on a single frame and the tower's edges are jagged. We shoot one ray per pixel, through its center, so we're back to yes or no.

The best fix is to shoot more rays. That's **supersampling**: move the ray to different spots inside the pixel and average. If the scene isn't moving, you can spread the work over time, with one ray per frame and a running average. This is what the uniform `u_jitter` is for, and `lighthouse.py` does exactly that. The offsets come from a **Halton sequence**, which covers the pixel more evenly than random numbers do.

Compared with a 256-sample render, the average error in 8-bit steps looks like this:

| Samples | 1 | 4 | 16 | 64 |
| :--- | ---: | ---: | ---: | ---: |
| Error | 7.2 | 3.9 | 1.8 | 0.7 |

Each fourfold increase roughly halves the error. That's typical of sampling: the first few samples are a bargain and the last few are a luxury.

Once things move, you can't just average, or everything smears. **Temporal anti-aliasing** handles that, and it's in Section 31. The live viewer doesn't do either, so its edges are rougher than the figure's.

#### What It Costs

The file `bench.py` times the main shader alone at 1920 by 1080, taking the best of 15 runs on an Apple M5 Max:

| Stage | 1 | 2 | 3 | 4 | 5 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Milliseconds | 1.8 | 1.9 | 2.9 | 4.9 | 6.3 |

Other programs were running, so trust these to within a millisecond or so. A 60-frames-per-second budget is 16.7 ms, so it fits comfortably *on this machine*. A phone or an older laptop could take many times longer. That's why the viewer has a resolution menu.

Where does it go? Shadows and occlusion call the scene function dozens more times per pixel. The sea adds a second march for reflections. If you had to make it twice as fast, you'd have options:

- **Bounding shapes.** Don't evaluate the house, bars and gallery unless you're near them. `sdRocks` already skips its noise this way.
- **Render the beam at half resolution** and enlarge it. Nobody looks for sharp edges in fog.
- **Bake the noise** into a texture.
- **Skip what doesn't move.** Only the beam, the sea and the clouds change. The rest could be drawn once.

#### Would You Really Do It This Way?

For a game, no. You'd build the lighthouse as a mesh. Rasterizing is far cheaper than marching, and an artist could edit it. You'd use this chapter's *lighting, fog, water and finishing*, which work the same on triangles. Full-scene ray marching shines for abstract art, demos, backgrounds, clouds, and learning. It's the only way to hold a whole renderer in your head at once.

#### What You Built

Look at the list: a camera, a modeler, a renderer with physically based materials, soft shadows, reflections, volumetric light, bloom, tone mapping and anti-aliasing. All of it is your own to change. There's no engine to blame.

> **Try It Yourself (as long as you like):** Make it yours. Pick a different place and time: a radio tower in snow, a desert observatory at noon, a pier at night. Keep the functions, change the shapes and the six or seven colors. Work in stages. Stop when you'd put it on a wall.

