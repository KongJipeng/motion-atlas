# Motion Atlas

**English** · [简体中文](README.zh-CN.md)

Compare a human BVH skeleton with a Unitree G1 on the same timeline. Scrub to a foot strike, loop a few frames, or turn off root centering to inspect how far each body travels. Motion Atlas runs locally with [mjviser](https://pypi.org/project/mjviser/), [Viser](https://github.com/nerfstudio-project/viser) and [MuJoCo](https://github.com/google-deepmind/mujoco).

![High knees. The BVH skeleton and G1 move together above a synchronized pelvis height chart.](docs/comparison.gif)

The repository includes the G1 model and **10 paired motions**. Each pair spans 144 frames at 30 Hz. The GIFs are offline renders of those same tracks, with the human pelvis in teal and G1 pelvis in blue on the chart.

## Install and run

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git. The project pins Python 3.13. The commands below were checked on Linux.

```sh
git clone https://github.com/KongJipeng/motion-atlas.git
cd motion-atlas
uv sync --locked
uv run --locked python app.py
```

Open [127.0.0.1:8082](http://127.0.0.1:8082/) in a WebGL-capable browser. Select a clip on the left and press **Space**. Press **Ctrl+C** in the terminal to stop. For another port, append `--port 8092`. Tabs on one server share the active motion and playback position.

For a remote machine, run the viewer there and forward the port from your laptop with `ssh -N -L 8082:127.0.0.1:8082 user@host`. The server listens on the loopback interface.

## Inspect a motion

| Compare poses | Loop a kick |
| --- | --- |
| ![A punch viewed as a human skeleton, a pair, and a robot from different angles](docs/views.gif) | ![Alternating kicks looping over frames 32 to 93 with the selected interval shaded](docs/loop.gif) |
| Select **Punch combinations**. Switch between 人体 (human), 对照 (pair) and 机器人 (robot). Drag to orbit. | Select **Alternating kicks**. Enter frame 32, press Enter and **B**. Repeat at frame 93. Press **B** again to clear the loop. |

| Control | Action |
| --- | --- |
| Space · ← / → | Play or pause · step one frame |
| Frame field or height chart | Enter a zero-based frame or drag the playhead |
| B | Mark the start, mark the end, then clear the interval |
| Speed menu | Slow down to 0.1× or speed up to 2× |
| Drag · right-drag · wheel | Orbit · pan · zoom |
| R | Reset the selected camera view |
| Crosshair · grid | Toggle horizontal root centering · toggle the floor |
| ⓘ beside the title | Inspect file paths, frame rate and any screening evidence |

The interface uses Chinese labels. The height chart shows metres. Both tracks start at the horizontal origin and face along +X. Centering removes horizontal root travel on each frame while preserving height.

## Use your own data

Use [demo/clips.csv](demo/clips.csv) as a template. Create a UTF-8 `clips.csv` alongside the files it references. Leave either the BVH or robot field empty for single-track playback. Paths are relative to the manifest directory.

```csv
name,category,fps,frames,bvh,robot
High knees,Run,30,144,HighKnees_FR.bvh,HighKnees_FR.npz
```

```sh
uv run --locked python app.py --data ./demo
```

Replace `./demo` with your directory. The human loader reads Y-up BVH in centimetres with a `Hips` root and samples it at the manifest frame rate. For a G1 NPZ like the examples, use these arrays.

| Array | Shape | Convention |
| --- | --- | --- |
| `root_pos_w` | T × 3 | Z-up, metres |
| `root_quat_w` | T × 4 | unit quaternion, wxyz |
| `joint_pos` | T × 29 | radians, ordered by `joint_names` |
| `joint_names` | 29 | string array of G1 MJCF joint names |

The demo includes high knees, punches, kicks, waving, left-foot hops, marching, crouched walking, an aeroplane run, clockwise turns and skipping. The G1 trajectories are kinematic fits for visual comparison. No controller or hardware tracking is implied.

## Optional dataset features

See [dataset layouts and screening](docs/datasets.md) for LAFAN1, BONES-SEED, N2 and additional G1 sources. The flat-ground filters appear when you supply a BONES-SEED audit. Use only trusted local motion files, especially for legacy PKL inputs.

## Checks and media

```sh
uv run --locked pytest -q
uv run --locked ruff check .
```

To regenerate the GIFs on Linux with EGL and DejaVu fonts available, run `MUJOCO_GL=egl uv run --locked --group media python render_demos.py`. This writes to `docs/` without opening the viewer.

## Credits

Motion excerpts come from [100STYLE by Ian Mason](https://www.ianxmason.com/100style/) via [Daniel Holden’s BVH retarget](https://github.com/orangeduck/100style-retarget), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We trimmed and resampled the recordings, removed finger channels, and produced G1 motion fits and animations. The G1 model comes from [mjlab](https://github.com/mujocolab/mjlab). See [attribution and third-party licenses](THIRD_PARTY.md) for provenance and changes.
