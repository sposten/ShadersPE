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

Look closely, because there's a bug in there that I left for you. The `rim` line calls `smoothstep` with the bigger number first.

#### Build in Layers

Notice the shape of that function. Start with a background color. For each thing you want to add, compute a **mask** between 0 and 1, then `mix` toward the new color by the mask. Nearly every 2D shader is a stack of those lines. Name your masks after what they are (`glass`, `rim`, `glow`) and the code explains itself.

When you can't tell what a value is doing, show it. `fragColor = vec4(vec3(glass), 1.0);` paints the mask as gray. That's your `print` statement for the rest of the guide.

> **Try It Yourself (10 mins):** Fix the `rim` line. Then predict each result before you compute it: `smoothstep(0.2, 0.8, 0.5)`, `smoothstep(0.0, 1.0, 0.25)`, `fract(-0.25)`, and `step(0.5, 0.5)`.

