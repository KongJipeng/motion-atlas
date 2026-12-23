# Motion Atlas

**English** · [简体中文](README.zh-CN.md) · [Install](#install-and-run) · [Search](#search-large-libraries) · [Controls](#pick-a-motion) · [Your data](#use-your-own-data)

Browse local motions, compare a human BVH skeleton with a Unitree G1, and loop any part of a clip. Built with [mjviser](https://pypi.org/project/mjviser/), [Viser](https://github.com/nerfstudio-project/viser) and [MuJoCo](https://github.com/google-deepmind/mujoco).

[![Switching languages mid-jump in the BONES-SEED viewer](docs/atlas.gif)](docs/interface.png)

BONES-SEED · [Motion Data by Bones Studio](https://bones.studio/) · [Full-size screenshot](docs/interface.png)

## Install and run

Install Git and [uv](https://docs.astral.sh/uv/getting-started/installation/). The project uses Python 3.13 and includes **10 paired 100STYLE clips**.

```sh
git clone https://github.com/KongJipeng/motion-atlas.git
cd motion-atlas
uv sync --locked
uv run --locked python app.py
```

Open [127.0.0.1:8082](http://127.0.0.1:8082/), select a motion and press **Space**. Use **中文 / EN** at the top right to switch languages. The viewer remembers your choice and keeps your filters and playback position.

Append `--port 8092` to change ports. Press **Ctrl+C** to stop. Tabs on the same server share playback. For remote access, run `ssh -N -L 8082:127.0.0.1:8082 user@host` on your laptop.

## Search large libraries

Search by name or category. All words must match. Order and capitalization don’t matter. The viewer highlights matches and shows 60 results per page.

| BONES-SEED · G1 · 142,220 entries | LAFAN1 · 77 entries |
| --- | --- |
| ![Narrow a jump search using the flat-ground and original filters](docs/bones-en.gif) | ![Search for a fall and recovery by subject](docs/lafan-en.gif) |
| `jump over obstacle` finds **136** clips. Choose **Flat** and **Original** for **7**. Add `002 A415` to find **1**. | `fallandgetup` finds **6** clips. Add `subject5` to find **1**. |

These recordings use local indexes. The BONES-SEED total includes mirrors. To try [BONES-SEED jumps](http://127.0.0.1:8082/?lang=en&source=BONES-SEED&support=keep&mirror=no&q=jump+over+obstacle) or [LAFAN1 recovery](http://127.0.0.1:8082/?lang=en&source=LAFAN1&q=fallandgetup+subject5), [load the corresponding data](#use-your-own-data) separately.

## Pick a motion

In the bundled library, select **Jump**, type `hop` and click **Left hop**. The current clip stays on screen until you select another row. Copy the URL to share the filters.

| Find a motion | Compare poses and loop a kick |
| --- | --- |
| ![Filter the demo library and select Left hop](docs/choose-motion.gif) | ![Switch views and loop frames 32–93 of Alternating kicks](docs/playback.gif) |

| Control | Action |
| --- | --- |
| **Space** · **← / →** | Play or pause · Step one frame. Speed ranges from 0.1× to 2×. |
| **B** or **A–B** | Set start, set end, then clear. Try frames `32` and `93` of **Alternating kicks**. |
| Timeline | Drag to seek or enter a frame number. The teal and blue curves show human and G1 pelvis height, respectively. |
| Camera | Drag to rotate, right-drag to pan, scroll to zoom. **R** resets the view. Turn off centering to see horizontal travel. |
| **ⓘ** | View source files, frame rate and screening evidence. |

<details>
<summary>Using the library on a phone</summary>

Tap the layers icon at the top left, filter the list and select a motion.

| Browse all ten clips | Filter to **Run** | Open **Aeroplane run** |
| --- | --- | --- |
| ![Library drawer showing all ten motions](docs/drawer.png) | ![Run filter returning High knees and Aeroplane run](docs/phone-filter.png) | ![The selected motion in the narrow-screen viewer](docs/phone-run.png) |

</details>

## Use your own data

Create a UTF-8 `clips.csv` using [the sample manifest](demo/clips.csv). Leave the BVH or robot field empty for a single track. Replace `./demo` with your directory.

```sh
uv run --locked python app.py --data ./demo
```

With [dataset indexes](docs/datasets.md), you can filter **BONES-SEED** by mirror status and screening label, compare **LAFAN1** GMR and Instinct tracks, or search **N2** by window ID. Only open trusted files, especially PKLs.

<details>
<summary>CSV, BVH and G1 NPZ formats</summary>

```csv
name,category,fps,frames,bvh,robot
High knees,Run,30,144,HighKnees_FR.bvh,HighKnees_FR.npz
```

The human loader reads Y-up BVH in centimetres with a `Hips` root and samples it at the manifest frame rate. For a G1 NPZ like the examples, use these arrays.

| Array | Shape | Convention |
| --- | --- | --- |
| `root_pos_w` | T × 3 | Z-up, metres |
| `root_quat_w` | T × 4 | unit quaternion, wxyz |
| `joint_pos` | T × 29 | radians, ordered by `joint_names` |
| `joint_names` | 29 | string array of G1 MJCF joint names |

</details>

<details>
<summary>Tests and offline renders</summary>

```sh
uv run --locked pytest -q
uv run --locked ruff check .
```

The optional browser check starts an isolated demo server and tests both languages, playback and mobile search. Install Chromium with Playwright or set `MOTION_ATLAS_CHROMIUM` to an existing Chromium executable and skip the install command.

```sh
uv run --locked --with playwright==1.65.2 playwright install chromium
uv run --locked --with playwright==1.65.2 pytest -q tests/browser.py
```

![High knees with synchronized pelvis height traces](docs/comparison.gif)

| Punch combinations | Alternating kicks |
| --- | --- |
| ![A punch shown in human, paired and robot modes](docs/views.gif) | ![A looping kick excerpt](docs/loop.gif) |

With EGL and DejaVu fonts on Linux, run `MUJOCO_GL=egl uv run --locked --group media python render_demos.py` to regenerate `comparison.gif`, `views.gif` and `loop.gif` in `docs/`.

</details>

## Credits

Use of the underlying BONES-SEED dataset is subject to the [BONES Motion Capture Dataset License Agreement](https://huggingface.co/datasets/bones-studio/seed/blob/main/LICENSE.md). The second search demo uses [Ubisoft La Forge’s LAFAN1](https://github.com/ubisoft/ubisoft-laforge-animation-dataset).

The bundled clips adapt [Ian Mason’s 100STYLE](https://www.ianxmason.com/100style/) via [Daniel Holden’s BVH retarget](https://github.com/orangeduck/100style-retarget) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We trimmed and resampled the motion, removed finger channels and fitted G1 poses for visual comparison. See [asset credits and licenses](THIRD_PARTY.md).
