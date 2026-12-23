# Motion Atlas

[English](README.md) · **简体中文**

在同一条时间轴上对照人体 BVH 骨架和 Unitree G1。你可以逐帧检查落脚时刻，循环播放某一段动作，也可以关闭根节点居中，观察两者的水平位移。工具使用 [mjviser](https://pypi.org/project/mjviser/)、[Viser](https://github.com/nerfstudio-project/viser) 和 [MuJoCo](https://github.com/google-deepmind/mujoco)，在本机运行。

![高抬腿动作的人体与 G1 同步对照，底部曲线显示两者的骨盆高度](docs/comparison.gif)

仓库内置 G1 模型和 **10 组配对动作**，每组 144 帧，帧率为 30 Hz。三张动图均由仓库内的轨迹离线渲染。底部青绿色曲线表示人体骨盆高度，蓝色表示 G1 骨盆高度。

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

## 复核一个动作

| 切换对照模式 | 循环查看踢腿 |
| --- | --- |
| ![出拳动作在人体、对照和机器人模式之间切换，并改变观察角度](docs/views.gif) | ![循环回放第 32 到 93 帧的踢腿动作，底部阴影标出选定区间](docs/loop.gif) |
| 选择 **Punch combinations**，切换「人体」「对照」「机器人」，拖动鼠标改变观察角度。 | 选择 **Alternating kicks**。输入第 32 帧，按回车，再按 **B**。在第 93 帧重复操作，开始区间循环。再按一次 **B** 清除区间。 |

| 操作 | 功能 |
| --- | --- |
| 空格 · ← / → | 播放或暂停 · 逐帧前后移动 |
| 帧号输入框或高度曲线 | 输入从 0 开始的帧号，或拖动播放指针 |
| B | 依次设置起点、终点、清除区间 |
| 倍速菜单 | 选择 0.1× 到 2× 倍速 |
| 左键拖动 · 右键拖动 · 滚轮 | 旋转 · 平移 · 缩放 |
| R | 恢复当前预设视角 |
| 准星 · 网格 | 开关根节点居中 · 开关地面网格 |
| 标题旁的 ⓘ | 查看文件路径、帧率和已有的筛选依据 |

高度曲线以米为单位。载入后将首帧的水平位置移到原点，初始朝向对齐 +X。居中模式逐帧消除水平位移，保留实际高度。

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

## 其他数据集和筛选

[LAFAN1、BONES-SEED、N2 及其他 G1 数据的目录与筛选说明](docs/datasets.md)列出了可选输入。提供 BONES-SEED 逐条判定表后，左栏会出现常规平地、依赖环境和待复核筛选。只加载可信的本地文件，尤其是旧版 PKL 文件。

## 测试与动图生成

```sh
uv run --locked pytest -q
uv run --locked ruff check .
```

在支持 EGL 且装有 DejaVu 字体的 Linux 系统中，运行 `MUJOCO_GL=egl uv run --locked --group media python render_demos.py` 可重新生成三张 GIF。输出目录为 `docs/`，无需启动可视化服务。

## 数据来源

人体动作取自 [Ian Mason 的 100STYLE](https://www.ianxmason.com/100style/)，使用 [Daniel Holden 重定向的 BVH 版本](https://github.com/orangeduck/100style-retarget)，适用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。示例经过片段截取、重采样和手指通道裁剪，再拟合为 G1 轨迹并生成动图。G1 模型来自 [mjlab](https://github.com/mujocolab/mjlab)。详见[署名及第三方许可](THIRD_PARTY.md)。
