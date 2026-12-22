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

![Left: a buoy shape with numbered-style distance rings spreading outward, blue outside and orange inside. Right: the same shape as a dark silhouette with a glowing lamp at sunset](figures/fig02_buoy.jpg)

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

