# Motion Atlas

**English** · [简体中文](README.zh-CN.md) · [Install](#install-and-run) · [Pick a motion](#pick-a-motion) · [Use your own data](#use-your-own-data)

Browse motions, compare a human BVH skeleton with a Unitree G1, and loop the moment a foot leaves the floor. The viewer runs locally with [mjviser](https://pypi.org/project/mjviser/), [Viser](https://github.com/nerfstudio-project/viser) and [MuJoCo](https://github.com/google-deepmind/mujoco).

[![The live Motion Atlas interface. Alternating kicks is selected in the ten-clip library at left. The 3D view and height chart show frame 72.](docs/interface.png)](docs/interface.png)

**Left** · Choose a library, filter the list and select a clip. **Center** · Inspect the two poses from the same camera. **Bottom** · Read the pelvis heights, scrub the timeline and mark a loop. The default library includes **10 paired motions** and the G1 model. Each clip lasts 4.8 seconds at 30 Hz.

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

## Pick a motion

![Recording of the motion picker. Choose Jump, type hop, select Left hop, then drag the timeline.](docs/choose-motion.gif)

Try the same search in the bundled library. The UI uses Chinese labels.

1. Under **动作库** (library), keep **Motion Atlas · G1** selected. The list shows all ten clips with a track icon and duration.
2. Change **全部类别** (all categories) to **Jump**. The list narrows to **Left hop** and **Skipping**.
3. Type `hop` in **搜索动作名称或类别** (search). Only **Left hop** remains. The current pose stays on screen while you filter.
4. Click **Left hop**. The highlighted row, title, frame count and height chart update together. Press **Space** to play, or drag the chart to inspect a landing.

Clear the search **and** reset the category to see all ten clips. Search ignores case and matches every word against the name and category. Try `upper punch` for **Punch combinations**. Hover over a row for its full name and category. Larger libraries show 60 results per page.

[Open the Jump list](http://127.0.0.1:8082/?source=Clips&category=Jump) · [Show Left hop](http://127.0.0.1:8082/?source=Clips&category=Jump&q=hop)

These links work while the local server is running. Copy the address to share **filters**. Selecting a row controls playback for everyone on that server. Each library remembers its filters while you switch between sources.

### On a narrow screen

Tap the layers icon at the top left to open the library. Choose a category, then tap a motion. The drawer closes and the viewer loads your selection.

| Browse all ten clips | Filter to **Run** | Open **Aeroplane run** |
| --- | --- | --- |
| ![Library drawer showing all ten motions](docs/drawer.png) | ![Run filter returning High knees and Aeroplane run](docs/phone-filter.png) | ![The selected motion in the narrow-screen viewer](docs/phone-run.png) |

## Inspect and replay

![Screen recording of the human, robot and paired views, front camera and A–B loop controls for Alternating kicks.](docs/playback.gif)

Select **Alternating kicks**. Switch between **人体** (human), **机器人** (robot) and **对照** (pair). Choose **正视** (front). Enter frame `32`, press Enter and **B**, then repeat at `93`. Playback loops over the highlighted interval. Press **B** again to clear it. To reproduce the first screenshot, pause at frame `72`.

| Area | Controls |
| --- | --- |
| Title | **ⓘ** opens the category, source files, frame rate and available screening evidence. Press **Esc** to close. |
| Camera | Choose 斜视 (oblique), 正视 (front) or 侧视 (side). Drag to orbit, right-drag to pan and scroll to zoom. **R** resets the view. |
| Right toolbar | The crosshair toggles horizontal root centering. Turn it off to see travel from the starting point. The grid button toggles the floor. |
| Pelvis height | Teal tracks the human and blue tracks G1, in metres. Drag the plot to seek. The graph is sampled and the numeric readouts follow the current frame. |
| Playback | **Space** plays or pauses. **← / →** step one frame. Use the frame field for a zero-based index. Move focus out of text fields before using shortcuts. |
| Loop and speed | **A–B** or **B** marks the two ends and clears them on the third press. The circular arrow toggles repeat. Choose a speed from 0.1× to 2×. |

Both tracks start at the horizontal origin facing +X. The viewer preserves vertical motion. A missing track disables the corresponding display modes.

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

## Dataset-specific controls

The default demo opens one library. Other controls appear when you load [compatible local indexes](docs/datasets.md). Use only trusted files, especially for legacy PKL inputs.

| Source | What to look for |
| --- | --- |
| LAFAN1 | With both G1 tracks available, use the **GMR / Instinct** selector beside the robot legend. Switching versions preserves the current frame and pauses playback. |
| BONES-SEED | Choose **原始** (original) or **镜像** (mirror). With an audit, select **全部** (all), **常规平地** (flat ground), **依赖环境** (environment required) or **待复核** (pending review). |
| N2 | Search by window ID or motion name. Each row shows its start time in the original clip. Screening labels apply to the source clip. |

![Optional review UI with the original direction and pending-review filter selected. Two illustrative clips are listed.](docs/review.png)

This screenshot uses a temporary audit over the ten **100STYLE** examples, with the two jumps marked for review to illustrate the controls. The counts are illustrative. No BONES-SEED motion files or screening decisions are included.

Click the badge beside the frame count to inspect the reason, original annotation and any flagged time ranges. For example, at 120 Hz, enter frame `216` to inspect a warning at 1.8 seconds. [Recording a decision](docs/datasets.md#bones-seed-screening--平地筛选) is a separate step. Playback alone leaves the labels unchanged.

## Checks and media

```sh
uv run --locked pytest -q
uv run --locked ruff check .
```

The library and playback GIFs above were captured from the browser with a pointer highlight and condensed timing. The three motion studies below use an offline renderer with the same motion files.

<details>
<summary>View the three offline renders and regeneration command</summary>

![High knees with synchronized pelvis height traces](docs/comparison.gif)

| Punch combinations | Alternating kicks |
| --- | --- |
| ![A punch shown in human, paired and robot modes](docs/views.gif) | ![A looping kick excerpt](docs/loop.gif) |

With EGL and DejaVu fonts on Linux, run `MUJOCO_GL=egl uv run --locked --group media python render_demos.py` to regenerate `comparison.gif`, `views.gif` and `loop.gif` in `docs/`.

</details>

## Credits

Motion excerpts come from [100STYLE by Ian Mason](https://www.ianxmason.com/100style/) via [Daniel Holden’s BVH retarget](https://github.com/orangeduck/100style-retarget), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We trimmed and resampled the recordings, removed finger channels, and produced G1 motion fits and animations. The G1 model comes from [mjlab](https://github.com/mujocolab/mjlab). See [attribution and third-party licenses](THIRD_PARTY.md) for provenance and changes.
