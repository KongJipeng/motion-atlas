"""Render the bundled examples offline for the two READMEs."""

import mujoco as mj
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from catalog import PROJECT, Catalog
from motion import MODELS, align, load

out = PROJECT / "docs"
out.mkdir(exist_ok=True)
w, h = 900, 410
xml = (
    MODELS["G1"]
    .read_text()
    .replace('meshdir="assets"', f'meshdir="{MODELS["G1"].parent}/assets"')
)
xml = xml.replace(
    "<asset>",
    """<visual>
 <global offwidth="1440" offheight="800" fovy="33"/>
 <quality shadowsize="2048" offsamples="4"/>
 <map shadowscale="0.6" shadowclip="4" fogstart="2" fogend="5"/>
 <rgba fog="0.925 0.95 0.97 1"/>
 <headlight ambient="0.44 0.47 0.51" diffuse="0.5 0.5 0.5" specular="0.12 0.13 0.14"/>
 </visual><asset>
 <texture type="skybox" builtin="gradient" rgb1=".87 .93 .96" rgb2=".92 .95 .96" width="512" height="512"/>
 <texture name="floor" type="2d" builtin="checker" rgb1=".745 .77 .783" rgb2=".75 .777 .79" mark="edge" markrgb=".62 .65 .68" width="128" height="128"/>
 <material name="plane" texture="floor" texrepeat="2 2" specular="0" texuniform="true"/>""",
)
xml = xml.replace(
    "<worldbody>",
    """<worldbody>
 <geom type="plane" size="0 0 .1" group="0" material="plane"/>
 <light type="directional" pos="2 -1 4" dir="-.5 .18 -1" diffuse=".39 .37 .34" specular=".18 .17 .15" castshadow="true"/>
 <light type="directional" pos="-2 0 4" dir=".6 0 -.8" diffuse=".16 .18 .22" castshadow="false"/>""",
)
m = mj.MjModel.from_xml_string(xml)
m.vis.global_.offwidth = 1440
m.vis.global_.offheight = 800
data = mj.MjData(m)
opt = mj.MjvOption()
opt.geomgroup[3] = 0
opt.sitegroup[:] = 0
cam = mj.MjvCamera()
cam.lookat[:] = [0, 0, 0.91]
cam.elevation = -10
cam.distance = 3.91
cat = Catalog()


def add_human(scene, b, xyz):
    def add(kind, r, a, c, end=None):
        g = scene.geoms[scene.ngeom]
        mj.mjv_initGeom(
            g, kind, np.full(3, r), a, np.eye(3).ravel(), np.array([*c, 1.0], dtype="f")
        )
        if end is not None:
            mj.mjv_connector(g, kind, r, a, end)
        scene.ngeom += 1

    for j, n in enumerate(b.names):
        a = xyz[j]
        r = (
            0.091
            if n == "Head"
            else 0.048
            if n in ("Hips", "Spine2") or n.endswith("Hand")
            else 0.036
        )
        add(
            mj.mjtGeom.mjGEOM_SPHERE,
            r,
            a,
            (0.025, 0.30, 0.32) if n != "Head" else (0.04, 0.59, 0.56),
        )
        if j:
            r = 0.044 if n.startswith("Spine") else 0.029 if "Toe" not in n else 0.021
            add(mj.mjtGeom.mjGEOM_CAPSULE, r, a, (0.04, 0.63, 0.59), xyz[b.parents[j]])


def font(sz, bold=False, mono=False):
    return ImageFont.truetype(
        "DejaVuSans" + ("Mono" if mono else "") + ("-Bold" if bold else "") + ".ttf", sz
    )


teal = "#047e77"
indigo = "#5062a0"
ink = "#183444"
muted = "#526b7a"


def draw_frame(render, c, t, az, mode="pair", span=(0, 143)):
    cam.azimuth = az + 180
    ang = np.deg2rad(az)
    shift = np.array([-np.sin(ang), np.cos(ang), 0]) * (0.93 if mode == "pair" else 0)
    data.qpos[:] = c.qpos[t]
    data.qpos[:2] = shift[:2]
    mj.mj_forward(m, data)
    opt.geomgroup[2] = int(mode != "human")
    render.update_scene(data, camera=cam, scene_option=opt)
    if mode != "robot":
        xyz = c.body.xyz[t] - shift
        xyz[:, :2] -= c.body.xyz[t, 0, :2]
        add_human(render.scene, c.body, xyz)
    a = render.render()
    img = Image.new("RGB", (w, h + 138), "#ffffff")
    img.paste(Image.fromarray(a).resize((w, h), Image.Resampling.LANCZOS), (0, 54))
    d = ImageDraw.Draw(img)
    d.text((24, 27), "MOTION  ATLAS", font=font(16, True), fill=teal, anchor="lm")
    d.line((185, 16, 185, 38), fill="#d6e1e7", width=2)
    d.text((208, 27), c.entry.name, font=font(18, True), fill=ink, anchor="lm")
    d.text(
        (w - 24, 27),
        f"{t:03d} / 143    {t / 30:04.2f} s",
        font=font(16, mono=True),
        fill=muted,
        anchor="rm",
    )
    for x, label, color in [
        (w // 4 if mode == "pair" else w // 2, "Human  /  BVH", teal),
        (3 * w // 4 if mode == "pair" else w // 2, "Unitree  /  G1", indigo),
    ]:
        if mode == "robot" and color == teal or mode == "human" and color == indigo:
            continue
        d.rounded_rectangle((x - 78, 68, x + 78, 93), radius=12, fill="white")
        d.text((x, 81), label, font=font(14, True), fill=color, anchor="mm")
    y = h + 54
    d.text((24, y + 22), "Pelvis height", font=font(14, True), fill=ink, anchor="lm")
    d.text(
        (24, y + 51),
        f"{c.body.xyz[t, 0, 2]:.3f} m",
        font=font(14, mono=True),
        fill=teal,
        anchor="lm",
    )
    d.text(
        (105, y + 51),
        f"{c.qpos[t, 2]:.3f} m",
        font=font(14, mono=True),
        fill=indigo,
        anchor="lm",
    )
    x1, x2 = 210, w - 28
    xs = np.linspace(x1, x2, 144)
    curves = [c.body.xyz[:, 0, 2], c.qpos[:, 2]]
    bot = min(map(min, curves))
    top = max(map(max, curves))
    d.rounded_rectangle((x1, y + 11, x2, y + 71), radius=7, fill="#f3f7f9")
    if span != (0, 143):
        d.rectangle((xs[span[0]], y + 11, xs[span[1]], y + 71), fill="#d7f2ed")
    for i in range(1, 8):
        d.line(
            (x1 + (x2 - x1) * i / 8, y + 12, x1 + (x2 - x1) * i / 8, y + 70),
            fill="#dae4e8",
        )
    for curve, color in zip(curves, [teal, indigo]):
        ys = y + 63 - 44 * (curve - bot) / (top - bot)
        d.line(list(zip(xs, ys)), fill=color, width=2)
        d.ellipse((xs[t] - 4, ys[t] - 4, xs[t] + 4, ys[t] + 4), fill=color)
    d.line((xs[t], y + 9, xs[t], y + 73), fill=ink, width=2)
    return img


def export(frames, file, delay):
    samples = Image.new("RGB", (w, (h + 138) * 6))
    for j, i in enumerate(np.linspace(0, len(frames) - 1, 6, dtype=int)):
        samples.paste(frames[i], (0, j * (h + 138)))
    pal = samples.quantize(colors=224)
    indexed = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    indexed[0].save(
        out / file,
        save_all=True,
        append_images=indexed[1:],
        optimize=True,
        loop=0,
        duration=delay,
    )
    print(file, (out / file).stat().st_size, flush=True)


if __name__ == "__main__":
    with mj.Renderer(m, width=1350, height=615) as rend:
        c = align(load(cat.items[0]))
        export(
            [draw_frame(rend, c, t, -108) for t in range(0, 144, 2)],
            "comparison.gif",
            [70, 60, 70] * 24,
        )
        c = align(load(cat.items[1]))
        export(
            [
                draw_frame(
                    rend,
                    c,
                    t,
                    -42 + 60 * np.sin(np.pi * t / 144),
                    ["human", "pair", "robot"][t // 48],
                )
                for t in range(0, 144, 2)
            ],
            "views.gif",
            [70, 60, 70] * 24,
        )
        c = align(load(cat.items[2]))
        export(
            [draw_frame(rend, c, t, -105, span=(32, 93)) for t in range(32, 94)],
            "loop.gif",
            80,
        )
