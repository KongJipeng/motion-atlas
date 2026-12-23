# Motion Atlas

[English](README.md) · **简体中文** · [安装与启动](#安装与启动) · [大库搜索](#大库搜索) · [选择动作](#选择动作) · [加载自己的数据](#加载自己的数据)

浏览本地动作库，在同一条时间轴上对照人体 BVH 骨架与 Unitree G1，循环查看任意片段。基于 [mjviser](https://pypi.org/project/mjviser/)、[Viser](https://github.com/nerfstudio-project/viser) 和 [MuJoCo](https://github.com/google-deepmind/mujoco) 构建。

[![查看 BONES-SEED 跨障碍动作时切换中英文](docs/atlas.gif)](docs/interface-zh.png)

BONES-SEED · [Motion Data by Bones Studio](https://bones.studio/) · [查看大图](docs/interface-zh.png)

## 安装与启动

先安装 Git 和 [uv](https://docs.astral.sh/uv/getting-started/installation/)。项目使用 Python 3.13，内置 **10 组 100STYLE 人体与 G1 配对动作**。

```sh
git clone https://github.com/KongJipeng/motion-atlas.git
cd motion-atlas
uv sync --locked
uv run --locked python app.py
```

打开 [127.0.0.1:8082](http://127.0.0.1:8082/)，点击左侧动作，按**空格**播放。点击右上角 **EN / 中文** 切换语言，页面会记住选择，并保留筛选条件和播放位置。

启动命令加 `--port 8092` 可更换端口，按 **Ctrl+C** 停止服务。同一服务的多个页面共享播放状态。远程访问时，在本地执行 `ssh -N -L 8082:127.0.0.1:8082 user@host`。

## 大库搜索

按动作名或类别搜索。多个词用空格分隔，需全部匹配，顺序和大小写不限。名称中的命中词会高亮，每页显示 60 条。

| BONES-SEED · G1 · 142,220 条 | LAFAN1 · 77 条 |
| --- | --- |
| ![搜索跨障碍动作并按平地和原始方向筛选](docs/bones-zh.gif) | ![按动作和受试者编号查找跌倒起身片段](docs/lafan-zh.gif) |
| 搜 `jump over obstacle` 得到 **136** 条，选「常规平地」和「原始」剩 **7** 条，再加 `002 A415` 剩 **1** 条。 | 搜 `fallandgetup` 得到 **6** 条，再加 `subject5` 剩 **1** 条。 |

动图录自本机索引，BONES-SEED 总数包含镜像。仓库未附这两个数据集。[加载本地数据](#加载自己的数据)后，可直接打开 [BONES-SEED 跨障碍](http://127.0.0.1:8082/?lang=zh&source=BONES-SEED&support=keep&mirror=no&q=jump+over+obstacle)或 [LAFAN1 跌倒起身](http://127.0.0.1:8082/?lang=zh&source=LAFAN1&q=fallandgetup+subject5)。

## 选择动作

在内置动作库中选 **Jump** 类别，输入 `hop`，点击 **Left hop**。筛选时保留当前画面，点击列表中的动作才会切换。复制网址可分享筛选条件。

| 搜索与选片 | 姿态对照与区间回放 |
| --- | --- |
| ![按类别和名称选中 Left hop](docs/choose-motion-zh.gif) | ![切换视角并循环查看交替踢腿的第 32 至 93 帧](docs/playback-zh.gif) |

| 控件 | 用法 |
| --- | --- |
| **空格** · **← / →** | 播放或暂停 · 逐帧移动。倍速可选 0.1× 至 2×。 |
| **B** 或 **A–B** | 依次设起点、设终点、清除区间。可用 **Alternating kicks** 的第 `32` 和 `93` 帧试一试。 |
| 时间轴 | 拖动曲线或输入帧号跳转。青绿色和蓝色分别表示人体和 G1 的骨盆高度。 |
| 相机 | 左键旋转，右键平移，滚轮缩放，按 **R** 重置。关闭居中可观察水平位移。 |
| **ⓘ** | 查看源文件、帧率和筛选依据。 |

<details>
<summary>手机选片演示</summary>

点击左上角图层按钮展开动作库，筛选后点击动作名。

| 展开 10 条动作 | 筛选 **Run** 类别 | 打开 **Aeroplane run** |
| --- | --- | --- |
| ![动作库抽屉展开，显示全部十条动作](docs/drawer-zh.png) | ![选择跑步类别后显示高抬腿和展臂跑](docs/phone-filter-zh.png) | ![点击展臂跑后返回窄屏对照画面](docs/phone-run-zh.png) |

</details>

## 加载自己的数据

参照[示例清单](demo/clips.csv)创建 UTF-8 编码的 `clips.csv`。只看人体或机器人时，将另一列留空。把下方的 `./demo` 换成自己的动作目录。

```sh
uv run --locked python app.py --data ./demo
```

加载[对应索引](docs/datasets.md)后，**BONES-SEED** 支持按镜像和环境依赖性筛选，**LAFAN1** 可切换 GMR 与 Instinct 轨迹，**N2** 可按窗口 ID 搜索。请只打开可信文件，尤其是 PKL。

<details>
<summary>CSV、BVH 和 G1 NPZ 格式</summary>

```csv
name,category,fps,frames,bvh,robot
High knees,Run,30,144,HighKnees_FR.bvh,HighKnees_FR.npz
```

人体轨迹支持以 `Hips` 为根节点、Y 轴向上、单位为厘米的 BVH，按清单帧率采样。示例中的 G1 NPZ 使用以下字段。

| 字段 | 形状 | 约定 |
| --- | --- | --- |
| `root_pos_w` | T × 3 | Z 轴向上，单位为米 |
| `root_quat_w` | T × 4 | 单位四元数，顺序为 wxyz |
| `joint_pos` | T × 29 | 关节角，单位为弧度，顺序对应 `joint_names` |
| `joint_names` | 29 | G1 MJCF 关节名字符串数组 |

</details>

<details>
<summary>测试命令与离线渲染演示</summary>

```sh
uv run --locked pytest -q
uv run --locked ruff check .
```

可选的浏览器测试会启动独立的样例服务，检查语言切换、回放和移动端搜索。已有 Chromium 时可将 `MOTION_ATLAS_CHROMIUM` 指向可执行文件，跳过下面的安装命令。

```sh
uv run --locked --with playwright==1.65.2 playwright install chromium
uv run --locked --with playwright==1.65.2 pytest -q tests/browser.py
```

![高抬腿动作及同步骨盆高度曲线](docs/comparison.gif)

| 组合出拳 | 交替踢腿 |
| --- | --- |
| ![出拳动作在人体、对照和机器人模式之间切换](docs/views.gif) | ![循环查看踢腿动作片段](docs/loop.gif) |

在支持 EGL 且装有 DejaVu 字体的 Linux 系统上，运行 `MUJOCO_GL=egl uv run --locked --group media python render_demos.py` 可在 `docs/` 下重新生成 `comparison.gif`、`views.gif` 和 `loop.gif`。

</details>

## 数据来源

BONES-SEED 数据受 [BONES Motion Capture Dataset License Agreement](https://huggingface.co/datasets/bones-studio/seed/blob/main/LICENSE.md) 约束。第二组搜索演示使用 [Ubisoft La Forge 的 LAFAN1](https://github.com/ubisoft/ubisoft-laforge-animation-dataset)。

内置动作来自 [Ian Mason 的 100STYLE](https://www.ianxmason.com/100style/) 和 [Daniel Holden 重定向的 BVH](https://github.com/orangeduck/100style-retarget)，适用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。示例经过截取、重采样和手指通道裁剪，再拟合 G1 姿态用于视觉对照。详见[署名及第三方许可](THIRD_PARTY.md)。
