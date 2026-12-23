# Motion Atlas

[English](README.md) · **简体中文** · [安装与启动](#安装与启动) · [选择动作](#选择动作) · [加载自己的数据](#加载自己的数据)

从动作库挑选片段，在同一条时间轴上对照人体 BVH 骨架与 Unitree G1，再循环查看脚离地或落地的瞬间。工具使用 [mjviser](https://pypi.org/project/mjviser/)、[Viser](https://github.com/nerfstudio-project/viser) 和 [MuJoCo](https://github.com/google-deepmind/mujoco)，在本机运行。

[![Motion Atlas 完整界面。左侧从 10 条动作中选中 Alternating kicks，中间对照人体和 G1，底部时间轴定位在第 72 帧。](docs/interface.png)](docs/interface.png)

**左栏选片**，切换动作库、搜索和筛选。**中间看姿态**，用同一个视角比较人体和机器人。**底部看时序**，读取骨盆高度、拖动进度和标记循环区间。默认动作库内置 G1 模型和 **10 组配对动作**，每组 4.8 秒、30 Hz。

## 安装与启动

先安装 [uv](https://docs.astral.sh/uv/getting-started/installation/) 和 Git。项目使用 Python 3.13，以下安装步骤在 Linux 上验证。

```sh
git clone https://github.com/KongJipeng/motion-atlas.git
cd motion-atlas
uv sync --locked
uv run --locked python app.py
```

用支持 WebGL 的浏览器打开 [127.0.0.1:8082](http://127.0.0.1:8082/)，点击左侧动作，按**空格**播放。在终端按 **Ctrl+C** 停止服务。切换端口可在启动命令后加 `--port 8092`。连接同一服务的多个页面共享选片和播放进度。

如果在远程机器上运行，在本地电脑执行 `ssh -N -L 8082:127.0.0.1:8082 user@host` 转发端口。服务只监听回环地址。

## 选择动作

![选片界面实录。先选 Jump 类别，再输入 hop，点击 Left hop，随后拖动时间轴查看落地。](docs/choose-motion.gif)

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
| ![动作库抽屉展开，显示全部十条动作](docs/drawer.png) | ![选择跑步类别后显示高抬腿和展臂跑](docs/phone-filter.png) | ![点击展臂跑后返回窄屏对照画面](docs/phone-run.png) |

## 姿态对照和区间回放

![真实操作录屏。切换人体、机器人、对照和正视角，给交替踢腿动作设置 A–B 循环。](docs/playback.gif)

选择 **Alternating kicks**，依次切换「人体」「机器人」「对照」，再将右侧视角调到「正视」。在帧号框输入 `32`，按回车，再按 **B**。在第 `93` 帧重复操作，播放器开始循环高亮区间。再按一次 **B** 清除区间。暂停在第 `72` 帧即可复现首页截图中的踢腿姿态。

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

![复核界面示例。左侧选中待复核和原始方向，列出两条动作，右侧显示选中的跳步动作和复核标签。](docs/review.png)

上图用仓库中的 10 组 **100STYLE** 动作搭配临时判定表，将两条跳跃动作标为待复核，演示分类筛选。图中数量仅用于演示。仓库没有附带 BONES-SEED 原始动作或复核结论。

点击帧数旁的分类标签，查看判定理由、原始标注和可疑时段。例如 120 Hz 的动作在 1.8 秒出现异常，可以直接跳到第 `216` 帧检查。仅浏览不会修改标签，记录决定的方法见[复核说明](docs/datasets.md#bones-seed-screening--平地筛选)。

## 测试与动图生成

```sh
uv run --locked pytest -q
uv run --locked ruff check .
```

上方选片和回放动图录自浏览器，添加了指针高亮并压缩了演示时长。下面三张动图使用相同动作文件离线渲染。

<details>
<summary>展开三张离线渲染动图和生成命令</summary>

![高抬腿动作及同步骨盆高度曲线](docs/comparison.gif)

| 组合出拳 | 交替踢腿 |
| --- | --- |
| ![出拳动作在人体、对照和机器人模式之间切换](docs/views.gif) | ![循环查看踢腿动作片段](docs/loop.gif) |

在支持 EGL 且装有 DejaVu 字体的 Linux 系统上，运行 `MUJOCO_GL=egl uv run --locked --group media python render_demos.py` 可在 `docs/` 下重新生成 `comparison.gif`、`views.gif` 和 `loop.gif`。

</details>

## 数据来源

人体动作取自 [Ian Mason 的 100STYLE](https://www.ianxmason.com/100style/)，使用 [Daniel Holden 重定向的 BVH 版本](https://github.com/orangeduck/100style-retarget)，适用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。示例经过片段截取、重采样和手指通道裁剪，再拟合为 G1 轨迹并生成动图。G1 模型来自 [mjlab](https://github.com/mujocolab/mjlab)。详见[署名及第三方许可](THIRD_PARTY.md)。
