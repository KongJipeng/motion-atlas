# Motion Atlas

[English](README.md) · **简体中文** · [安装与启动](#安装与启动) · [大库搜索](#大库搜索) · [选择动作](#选择动作) · [加载自己的数据](#加载自己的数据)

从动作库中挑选片段，用同一条时间轴对照人体 BVH 骨架与 Unitree G1，再循环查看起跳和落地的瞬间。Motion Atlas 基于 [mjviser](https://pypi.org/project/mjviser/)、[Viser](https://github.com/nerfstudio-project/viser) 和 [MuJoCo](https://github.com/google-deepmind/mujoco)，在本机运行。

[![BONES-SEED 跨越障碍动作。在第 245 帧切换中英文，左侧保留 7 条筛选结果，当前动作和时间轴保持不变。](docs/atlas.gif)](docs/interface-zh.png)

**BONES-SEED** · [Motion Data by Bones Studio](https://bones.studio/) · [中文大图](docs/interface-zh.png) · [English screenshot](docs/interface.png)

点击右上角 **EN** 或 **中文** 即可切换语言。页面保留当前筛选条件、页码、选中动作、播放位置和 A–B 区间。首次打开跟随浏览器语言，之后记住手动选择。动作名、类别和源数据标注保留原文。

## 大库搜索

以下动图录自本机的两个真实动作库。下拉菜单显示整库条数，列表上方显示筛选后的命中数，每页加载 **60 条**。搜索不区分大小写，空格分隔的词需要全部匹配动作名或类别，名称中的命中词会高亮。

| BONES-SEED · G1 · 142,220 条 | LAFAN1 · 77 条 |
| --- | --- |
| ![输入 jump over obstacle，选择常规平地和原始方向，再按编号定位到一条动作。](docs/bones-zh.gif) | ![浏览 LAFAN1 第二页，输入 fallandgetup 和 subject5，点击选中跌倒起身动作。](docs/lafan-zh.gif) |
| 搜索 `jump` 得到 **13,803** 条，补全为 `jump over obstacle` 后剩 **136** 条。选「常规平地」剩 **14** 条，再选「原始」剩 **7** 条。追加 `002 A415` 锁定 **1** 条。 | 先翻页浏览 **77** 条动作。搜索 `fall` 得到 **8** 条，补全为 `fallandgetup` 后剩 **6** 条。追加 `subject5` 后剩 **1** 条，点击即可载入。 |

BONES-SEED 总数包含镜像，平地分类来自本机筛选表，实际条数以你的索引为准。已有[对应的本地索引](docs/datasets.md)时，运行 `uv run --locked python app.py --data "$HOME/Datasets/motions"`，即可打开 [BONES-SEED 跨障碍](http://127.0.0.1:8082/?lang=zh&source=BONES-SEED&support=keep&mirror=no&q=jump+over+obstacle)或 [LAFAN1 跌倒起身](http://127.0.0.1:8082/?lang=zh&source=LAFAN1&q=fallandgetup+subject5)。仓库提供界面录屏和 **10 组可直接播放的 100STYLE 配对样例**。BONES-SEED 和 LAFAN1 的原始数据及索引保留在本机。

## 安装与启动

先安装 [uv](https://docs.astral.sh/uv/getting-started/installation/) 和 Git。项目使用 Python 3.13，以下安装步骤在 Linux 上验证。

```sh
git clone https://github.com/KongJipeng/motion-atlas.git
cd motion-atlas
uv sync --locked
uv run --locked python app.py
```

用支持 WebGL 的浏览器打开[默认界面](http://127.0.0.1:8082/)、[中文界面](http://127.0.0.1:8082/?lang=zh)或[英文界面](http://127.0.0.1:8082/?lang=en)，点击左侧动作，按**空格**播放。在终端按 **Ctrl+C** 停止服务。切换端口可在启动命令后加 `--port 8092`。连接同一服务的多个页面共享选片和播放进度。

如果在远程机器上运行，在本地电脑执行 `ssh -N -L 8082:127.0.0.1:8082 user@host` 转发端口。服务只监听回环地址。

## 选择动作

![选片界面实录。先选 Jump 类别，再输入 hop，点击 Left hop，随后拖动时间轴查看落地。](docs/choose-motion-zh.gif)

用内置动作库跟着做一次，便能看清左栏筛选和右侧播放的关系。

1. 在**动作库**中选择 **Motion Atlas · G1**。列表包含 10 条动作，每行显示轨迹类型图标、动作名和时长。
2. 把**全部类别**切换到 **Jump**，列表只剩 **Left hop** 和 **Skipping**。
3. 在**搜索动作名称或类别**里输入 `hop`，只剩 **Left hop**。筛选时，右侧继续显示当前动作。
4. 点击 **Left hop**。左栏高亮、顶部标题、帧数和底部曲线一起更新。按**空格**播放，或拖动高度曲线查看落地瞬间。

想回到全部 10 条动作，清空搜索词并把类别切回「全部类别」。搜索忽略大小写，空格分隔的词需要全部匹配动作名或类别。例如输入 `upper punch` 可找到 **Punch combinations**。鼠标悬停可看完整名称和类别。大型动作库每页显示 60 条，用左栏底部箭头翻页。

[打开 Jump 列表](http://127.0.0.1:8082/?source=Clips&category=Jump) · [只列出 Left hop](http://127.0.0.1:8082/?source=Clips&category=Jump&q=hop)

启动本地服务后可使用这些链接。复制地址可以分享**筛选条件**，点击某一行才会切换同一服务上的共享播放画面。切换动作库再返回时，左栏保留各自的筛选条件。

### 在窄屏上选片

点击左上角的图层按钮展开动作库。选择类别，再点击动作名。抽屉自动收起，主画面随即载入所选动作。

| 展开 10 条动作 | 筛选 **Run** 类别 | 打开 **Aeroplane run** |
| --- | --- | --- |
| ![动作库抽屉展开，显示全部十条动作](docs/drawer-zh.png) | ![选择跑步类别后显示高抬腿和展臂跑](docs/phone-filter-zh.png) | ![点击展臂跑后返回窄屏对照画面](docs/phone-run-zh.png) |

## 姿态对照和区间回放

![真实操作录屏。切换人体、机器人、对照和正视角，给交替踢腿动作设置 A–B 循环。](docs/playback-zh.gif)

选择 **Alternating kicks**，依次切换「人体」「机器人」「对照」，再将右侧视角调到「正视」。在帧号框输入 `32`，按回车，再按 **B**。在第 `93` 帧重复操作，播放器开始循环高亮区间。再按一次 **B** 清除区间。暂停在第 `72` 帧即可查看踢腿姿态。

| 界面区域 | 用法 |
| --- | --- |
| 动作标题 | 点击 **ⓘ** 查看类别、文件路径、帧率和已有的筛选依据。按 **Esc** 关闭。 |
| 相机视角 | 在斜视、正视和侧视之间切换。左键拖动旋转，右键拖动平移，滚轮缩放，按 **R** 恢复预设视角。 |
| 右侧工具栏 | 准星按钮控制根节点居中。关闭后可观察相对起点的水平位移。网格按钮控制地面显示。 |
| 骨盆高度 | 青绿色代表人体，蓝色代表 G1，单位为米。拖动曲线可跳转。曲线为抽样预览，数值对应当前帧。 |
| 播放控制 | **空格**播放或暂停，**← / →** 逐帧移动，帧号从 0 开始。使用快捷键前先退出输入框。 |
| 循环与倍速 | 点击 **A–B** 或按 **B** 依次设起点、设终点、清除区间。环形箭头开关循环，倍速可选 0.1× 到 2×。 |

两条轨迹首帧的水平位置归零，初始朝向对齐 +X，保留垂直运动。仅有人体或机器人轨迹时，缺少数据的显示模式会自动禁用。

## 加载自己的数据

参照 [demo/clips.csv](demo/clips.csv)，在动作目录创建 UTF-8 编码的 `clips.csv`。相对路径从清单所在目录解析。只看人体或机器人时，将另一列留空即可。

```csv
name,category,fps,frames,bvh,robot
High knees,Run,30,144,HighKnees_FR.bvh,HighKnees_FR.npz
```

```sh
uv run --locked python app.py --data ./demo
```

将 `./demo` 换成自己的动作目录。人体轨迹支持以 `Hips` 为根节点、Y 轴向上、单位为厘米的 BVH，按清单帧率采样。示例中的 G1 NPZ 使用以下字段。

| 字段 | 形状 | 约定 |
| --- | --- | --- |
| `root_pos_w` | T × 3 | Z 轴向上，单位为米 |
| `root_quat_w` | T × 4 | 单位四元数，顺序为 wxyz |
| `joint_pos` | T × 29 | 关节角，单位为弧度，顺序对应 `joint_names` |
| `joint_names` | 29 | G1 MJCF 关节名字符串数组 |

示例包含高抬腿、组合出拳、交替踢腿、挥手行走、左脚单腿跳、行进踏步、屈膝行走、展臂跑、顺时针旋转和跳步。G1 轨迹由人体动作进行运动学拟合，用于视觉对照，尚未验证控制器跟踪或实机执行效果。

## 不同动作库的专用功能

默认演示只有一个动作库。加载[对应的本地数据索引](docs/datasets.md)后，界面会按数据类型显示更多控件。只加载可信文件，尤其是旧版 PKL 文件。

| 数据源 | 可用功能 |
| --- | --- |
| LAFAN1 | 同一动作有两版 G1 轨迹时，在机器人图例旁切换 **GMR / Instinct**。切换后暂停并保留当前帧，方便比较重定向结果。 |
| BONES-SEED | 可按**原始、镜像**筛选。加载逐条判定表后，左栏显示**全部、常规平地、依赖环境、待复核**四个分类及各自数量。 |
| N2 | 可按窗口 ID 或动作名搜索。列表前缀显示窗口在原片中的起始时间，筛选标签沿用原片判定。 |

点击帧数旁的分类标签，查看判定理由、原始标注和可疑时段。例如 120 Hz 的动作在 1.8 秒出现异常，可以直接跳到第 `216` 帧检查。仅浏览不会修改标签，记录决定的方法见[复核说明](docs/datasets.md#bones-seed-screening--平地筛选)。

## 测试与动图生成

```sh
uv run --locked pytest -q
uv run --locked ruff check .
```

可选的浏览器测试会启动独立的样例服务，检查语言切换、回放和移动端搜索。已有 Chromium 时可将 `MOTION_ATLAS_CHROMIUM` 指向可执行文件，跳过下面的安装命令。

```sh
uv run --locked --with playwright==1.65.2 playwright install chromium
uv run --locked --with playwright==1.65.2 pytest -q tests/browser.py
```

上方界面动图由浏览器实录帧合成，添加了指针高亮并调整了播放节奏。下面三张动图使用仓库内的 100STYLE 片段离线渲染。

<details>
<summary>展开三张离线渲染动图和生成命令</summary>

![高抬腿动作及同步骨盆高度曲线](docs/comparison.gif)

| 组合出拳 | 交替踢腿 |
| --- | --- |
| ![出拳动作在人体、对照和机器人模式之间切换](docs/views.gif) | ![循环查看踢腿动作片段](docs/loop.gif) |

在支持 EGL 且装有 DejaVu 字体的 Linux 系统上，运行 `MUJOCO_GL=egl uv run --locked --group media python render_demos.py` 可在 `docs/` 下重新生成 `comparison.gif`、`views.gif` 和 `loop.gif`。

</details>

## 数据来源

BONES-SEED 界面演示使用 [Bones Studio 的动作数据](https://bones.studio/)，原始数据受 [BONES Motion Capture Dataset License Agreement](https://huggingface.co/datasets/bones-studio/seed/blob/main/LICENSE.md) 约束。LAFAN1 演示展示 [Ubisoft La Forge 的 LAFAN1](https://github.com/ubisoft/ubisoft-laforge-animation-dataset) 本地索引的检索过程。

仓库内置的 10 组人体动作取自 [Ian Mason 的 100STYLE](https://www.ianxmason.com/100style/)，使用 [Daniel Holden 重定向的 BVH 版本](https://github.com/orangeduck/100style-retarget)，适用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。示例经过片段截取、重采样和手指通道裁剪，再拟合为 G1 轨迹并生成动图。G1 模型来自 [mjlab](https://github.com/mujocolab/mjlab)。详见[署名及第三方许可](THIRD_PARTY.md)。
