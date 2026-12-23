# Local datasets · 本机数据集

[English](../README.md) · [简体中文](../README.zh-CN.md)

The bundled [manifest](../demo/clips.csv) is the simplest starting point. Use the optional layouts below for existing dataset indexes. Each source is independent. Paths in `clips.csv`, `lafan1.csv` and `other_g1.csv` are absolute or relative to their parent directory. Only use trusted files.

普通动作只需参照[示例清单](../demo/clips.csv)。已有索引可以使用下表的格式，各项独立可选。前三种 CSV 支持绝对路径或相对清单目录的路径。只加载可信文件。

| Input / 输入 | Required columns or files / 必备字段或文件 |
| --- | --- |
| `clips.csv` | `name,category,fps,frames,bvh,robot` |
| `lafan1.csv` | `name,frames,fps,bvh,g1_pkl,g1_instinct_npz` |
| `other_g1.csv` | `source,name,frames,fps,human_bvh,path` |
| `BONES-SEED/index.csv` | `name,category,action,mirrored,fps,frames,bvh,g1_csv,n2_window_ids` |
| `BONES-SEED/N2/all.json` | Array of objects with `bvh,category,frames,fps,path,mirrored,start_s` |
| `BONES-SEED/environment_audit.csv` | Optional screening results aligned with the full index / 可选的全量逐条筛选结果 |

```sh
export MOTION_ATLAS_DATA="$HOME/Datasets/motions"
uv run --locked python app.py --data "$MOTION_ATLAS_DATA"
```

Set `MOTION_ATLAS_N2` to an N2 MJCF for N2 playback. For SONIC, set `MOTION_ATLAS_SONIC` to its G1 MJCF. `MOTION_ATLAS_G1` overrides the bundled 29-joint G1 model. Each XML needs its referenced meshes. The two G1 variants in `lafan1.csv` can be switched during playback when both are provided.

使用 N2 时用 `MOTION_ATLAS_N2` 指定 N2 MJCF。使用 SONIC 时用 `MOTION_ATLAS_SONIC` 指定对应的 G1 MJCF。`MOTION_ATLAS_G1` 可替换内置 29 关节模型。请保留 XML 引用的网格文件。如果 LAFAN1 的两种 G1 轨迹齐全，播放时可以切换版本。

## BONES-SEED screening · 平地筛选

Obtain the source data separately under its [dataset license](https://huggingface.co/datasets/bones-studio/seed/blob/main/LICENSE.md). Screening requires 120 Hz paired files and both metadata files under `BONES-SEED/metadata/`. Supply `seed_metadata_v004.csv` and `seed_metadata_v002_temporal_labels.jsonl`. Match the row order of v004. Use the exact filenames in its `filename` column, `True` or `False` for mirrored, and paths prefixed with `raw/` relative to the resolved index. Separate optional N2 window IDs with `|`.

请按[数据集许可](https://huggingface.co/datasets/bones-studio/seed/blob/main/LICENSE.md)单独取得数据。筛选需要 120 Hz 配对数据，在 `BONES-SEED/metadata/` 下放置上述两个标注文件。清单使用 v004 的行顺序和文件名，镜像标记填 `True` 或 `False`。动作路径相对解析软链接后的索引目录，以 `raw/` 开头。可选的 N2 窗口编号以 `|` 分隔。

```sh
export MOTION_ATLAS_DATA="$HOME/Datasets/motions"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --locked python support_scan.py --workers 4
uv run --locked python screen.py
uv run --locked python app.py --review
```

The scan samples G1 kinematics at 20 Hz. The classifier combines motion labels, support geometry and selected BVH checks. It estimates whether the body needs extra support. It does not measure contact forces. The results are written to `flat_ground.csv`, `environment_required.csv`, `environment_review.csv`, `environment_audit.csv` and `environment_summary.json` in the BONES-SEED directory, replacing earlier outputs. Restart the viewer to reload them. If no review items remain, `--review` exits.

筛选用 20 Hz 的 G1 正向运动学、动作标注和部分人体轨迹判断身体是否借助额外支撑，未测量接触力。运行后会更新 BONES-SEED 目录中的常规平地、依赖环境、待复核、逐条判定和汇总文件，覆盖同名旧结果。重启服务后生效。没有待复核动作时，`--review` 会提示并退出。

To record decisions for pending clips, add `environment_decisions.csv` with columns `name,status,keyword`. Use the original name without the mirror suffix and a status of `keep` or `exclude`. The keyword may be empty. Rerun `screen.py` to apply those decisions to both directions. N2 inherits the source clip's classification.

人工复核时在 `environment_decisions.csv` 中按 `name,status,keyword` 记录。填写原片名，省略镜像后缀，状态为 `keep` 或 `exclude`，关键词可留空。再运行 `screen.py`，决定只对相应的待复核原片及其镜像生效。N2 沿用原片分类。
