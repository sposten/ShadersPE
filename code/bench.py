"""GPU time for each lighthouse stage at 1920x1080. Best of 15 runs each."""
import numpy as np
from glslhost import HERE, Host

host, size = Host(), (1920, 1080)
print(host.ctx.info["GL_RENDERER"], size)
for stage in range(1, 7):
    vao = host.program(HERE / "lighthouse.frag", {"STAGE": stage})
    tex = host.ctx.texture(size, 4, dtype="f2")
    fbo = host.ctx.framebuffer([tex])
    fbo.use()
    for name, v in (("u_resolution", size), ("u_time", 2.0)):
        if name in vao.program:
            vao.program[name] = v
    times = []
    for _ in range(15):
        q = host.ctx.query(time=True)
        with q:
            vao.render(vertices=3)
        host.ctx.finish()
        times.append(q.elapsed / 1e6)
    steps = np.frombuffer(host.run(HERE / "lighthouse.frag", (480, 270), {"STAGE": stage, "SHOW_STEPS": 1}, "f4",
                                   u_time=2.0).read(), np.float32)[::4]
    print(f"stage {stage}: {min(times):5.2f} ms   march steps per pixel: mean {steps.mean():.0f}, max {steps.max():.0f}")
