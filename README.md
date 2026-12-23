# Motion Atlas

**English** · [简体中文](README.zh-CN.md) · [Install](#install-and-run) · [Search large libraries](#search-large-libraries) · [Pick a motion](#pick-a-motion) · [Use your own data](#use-your-own-data)

Search a local motion library, compare a human BVH skeleton with a Unitree G1, and loop a landing frame by frame. Motion Atlas runs locally with [mjviser](https://pypi.org/project/mjviser/), [Viser](https://github.com/nerfstudio-project/viser) and [MuJoCo](https://github.com/google-deepmind/mujoco).

[![BONES-SEED jump at frame 245. The viewer switches between English and Chinese while preserving the seven filtered results, active motion and timeline.](docs/atlas.gif)](docs/interface.png)

**BONES-SEED** · [Motion Data by Bones Studio](https://bones.studio/) · [Full-size screenshot](docs/interface.png) · [中文截图](docs/interface-zh.png)

Click **中文** or **EN** in the upper right to switch languages without reloading. The viewer keeps the filters, page, selection, playback position and A–B interval. The first visit follows your browser language. Later visits use your saved choice. Motion names, categories and source annotations retain their original text.

## Search large libraries

These recordings use two local indexes. Each menu shows the library size. The count above the results tracks your filters, and the list loads **60 matches per page**. Search ignores case and requires every space-separated term to match the name or category. Matching text in names is highlighted.

| BONES-SEED · G1 · 142,220 entries | LAFAN1 · 77 entries |
| --- | --- |
| ![Search jump, add over obstacle, filter to flat ground and originals, then isolate one take by its identifiers.](docs/bones-en.gif) | ![Page through LAFAN1, search for fallAndGetUp and add subject5 to select one motion.](docs/lafan-en.gif) |
| Search `jump` → **13,803**. Refine to `jump over obstacle` → **136**. Select **Flat** → **14**, then **Original** → **7**. Add `002 A415` to isolate **1** take. | Page through **77** clips. Search `fall` → **8**, then `fallandgetup` → **6**. Add `subject5` to find **1** clip. Click the row to load it. |

BONES-SEED totals include mirrored entries. The flat-ground labels come from the local screening table. Counts vary with your files. To try these searches with [compatible local indexes](docs/datasets.md), run `uv run --locked python app.py --data "$HOME/Datasets/motions"` and open [BONES-SEED jumps](http://127.0.0.1:8082/?lang=en&source=BONES-SEED&support=keep&mirror=no&q=jump+over+obstacle) or [LAFAN1 fall and recovery](http://127.0.0.1:8082/?lang=en&source=LAFAN1&q=fallandgetup+subject5). The repository includes the recordings and **10 playable 100STYLE pairs**. BONES-SEED and LAFAN1 data and indexes stay on the host.

## Install and run

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git. The project pins Python 3.13. The commands below were checked on Linux.

```sh
git clone https://github.com/KongJipeng/motion-atlas.git
cd motion-atlas
uv sync --locked
uv run --locked python app.py
```

Open the [viewer](http://127.0.0.1:8082/) in a WebGL-capable browser. Use [English](http://127.0.0.1:8082/?lang=en) or [简体中文](http://127.0.0.1:8082/?lang=zh) to override the language for a link. Select a clip on the left and press **Space**. Press **Ctrl+C** in the terminal to stop. For another port, append `--port 8092`. Tabs on one server share the active motion and playback position.

For a remote machine, run the viewer there and forward the port from your laptop with `ssh -N -L 8082:127.0.0.1:8082 user@host`. The server listens on the loopback interface.

## Pick a motion

![Recording of the motion picker. Choose Jump, type hop, select Left hop, then drag the timeline.](docs/choose-motion.gif)

Try the bundled library after starting the viewer without `--data`.

1. Under **Library**, keep **Motion Atlas · G1** selected. The list shows all ten clips with a track icon and duration.
2. Change **All categories** to **Jump**. The list narrows to **Left hop** and **Skipping**.
3. Type `hop` in **Search by name or category**. Only **Left hop** remains. The current pose stays on screen while you filter.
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

Select **Alternating kicks**. Switch between **Human**, **Robot** and **Compare**. Choose **Front**. Enter frame `32`, press Enter and **B**, then repeat at `93`. Playback loops over the highlighted interval. Press **B** again to clear it. Pause at frame `72` to inspect the kick.

| Area | Controls |
| --- | --- |
| Title | **ⓘ** opens the category, source files, frame rate and available screening evidence. Press **Esc** to close. |
| Camera | Choose **Oblique**, **Front** or **Side**. Drag to orbit, right-drag to pan and scroll to zoom. **R** resets the view. |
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
| BONES-SEED | Choose **Original** or **Mirrored**. With a screening table, choose **All**, **Flat** (flat ground), **Assisted** (environmental support required) or **Review** (pending review). |
| N2 | Search by window ID or motion name. Each row shows its start time in the original clip. Screening labels apply to the source clip. |

Click the badge beside the frame count to inspect the reason, original annotation and any flagged time ranges. For example, at 120 Hz, enter frame `216` to inspect a warning at 1.8 seconds. [Recording a decision](docs/datasets.md#bones-seed-screening--平地筛选) is a separate step. Playback alone leaves the labels unchanged.

## Checks and media

```sh
uv run --locked pytest -q
uv run --locked ruff check .
```

The optional browser check starts an isolated demo server and tests both languages, playback and mobile search. Install Chromium with Playwright or set `MOTION_ATLAS_CHROMIUM` to an existing Chromium executable and skip the install command.

```sh
uv run --locked --with playwright==1.65.2 playwright install chromium
uv run --locked --with playwright==1.65.2 pytest -q tests/browser.py
```

The interface GIFs use frames captured in the browser with pointer highlights and adjusted timing. The three offline renders below use the bundled 100STYLE clips.

<details>
<summary>View the three offline renders and regeneration command</summary>

![High knees with synchronized pelvis height traces](docs/comparison.gif)

| Punch combinations | Alternating kicks |
| --- | --- |
| ![A punch shown in human, paired and robot modes](docs/views.gif) | ![A looping kick excerpt](docs/loop.gif) |

With EGL and DejaVu fonts on Linux, run `MUJOCO_GL=egl uv run --locked --group media python render_demos.py` to regenerate `comparison.gif`, `views.gif` and `loop.gif` in `docs/`.

</details>

## Credits

BONES-SEED demonstration · [Motion Data by Bones Studio](https://bones.studio/). Use of the underlying dataset is subject to the [BONES Motion Capture Dataset License Agreement](https://huggingface.co/datasets/bones-studio/seed/blob/main/LICENSE.md). The LAFAN1 recording shows searches over a local index of [Ubisoft La Forge’s LAFAN1](https://github.com/ubisoft/ubisoft-laforge-animation-dataset).

The ten bundled motion excerpts come from [100STYLE by Ian Mason](https://www.ianxmason.com/100style/) via [Daniel Holden’s BVH retarget](https://github.com/orangeduck/100style-retarget), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We trimmed and resampled the recordings, removed finger channels, and produced G1 motion fits and animations. The G1 model comes from [mjlab](https://github.com/mujocolab/mjlab). See [attribution and third-party licenses](THIRD_PARTY.md) for provenance and changes.
