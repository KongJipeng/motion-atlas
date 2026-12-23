import json
import os
import pickle
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import mujoco as mj
import numpy as np
from scipy.spatial.transform import Rotation

from catalog import PROJECT, Entry

MODELS = {
    "G1": Path(
        os.environ.get("MOTION_ATLAS_G1", PROJECT / "assets/unitree_g1/g1.xml")
    ).expanduser(),
    "N2": Path(
        os.environ.get("MOTION_ATLAS_N2", PROJECT / "assets/n2/n2_18dof.xml")
    ).expanduser(),
}
SONIC_XML = Path(
    os.environ.get("MOTION_ATLAS_SONIC", PROJECT / "assets/sonic/g1_29dof.xml")
).expanduser()
ISAAC_TO_G1 = [
    0,
    3,
    6,
    9,
    13,
    17,
    1,
    4,
    7,
    10,
    14,
    18,
    2,
    5,
    8,
    11,
    15,
    19,
    21,
    23,
    25,
    27,
    12,
    16,
    20,
    22,
    24,
    26,
    28,
]
G1_NAMES = (
    [
        f"{side}_{joint}_joint"
        for side in ("left", "right")
        for joint in (
            "hip_pitch",
            "hip_roll",
            "hip_yaw",
            "knee",
            "ankle_pitch",
            "ankle_roll",
        )
    ]
    + ["waist_yaw_joint", "waist_roll_joint", "waist_pitch_joint"]
    + [
        f"{side}_{joint}_joint"
        for side in ("left", "right")
        for joint in (
            "shoulder_pitch",
            "shoulder_roll",
            "shoulder_yaw",
            "elbow",
            "wrist_roll",
            "wrist_pitch",
            "wrist_yaw",
        )
    ]
)


@lru_cache
def model(kind, sonic=False):
    if not MODELS[kind].is_file():
        raise FileNotFoundError(f"Set MOTION_ATLAS_{kind} to the {kind} MJCF path")
    spec = mj.MjSpec.from_file(str(MODELS[kind]))
    if kind == "N2":
        for geom in list(spec.geoms):
            if geom.group == 0:
                spec.delete(geom)
    if sonic:
        # SONIC 使用另一版 G1 的腰部和肩部安装位置，沿用本机可用的 G1 网格。
        source = mj.MjSpec.from_file(str(SONIC_XML))
        for name in (
            "waist_roll_link",
            "torso_link",
            "left_shoulder_pitch_link",
            "right_shoulder_pitch_link",
        ):
            spec.body(name).pos[:] = source.body(name).pos
    m = spec.compile()
    if kind == "G1" and joint_names(m) != G1_NAMES:
        raise ValueError("G1 关节顺序与 GMR 和 IsaacLab 映射不一致")
    return m


def joint_names(m):
    return [m.joint(i).name for i in range(1, m.njnt)]


def reorder(data, names, target):
    if (
        len(names) != data.shape[1]
        or len(target) != len(names)
        or set(names) != set(target)
    ):
        raise ValueError("动作关节与模型不匹配")
    return data[:, [names.index(name) for name in target]]


class ArrayReader(pickle.Unpickler):
    def find_class(self, module, name):
        if (
            module in ("numpy.core.multiarray", "numpy._core.multiarray")
            and name == "_reconstruct"
        ):
            return np._core.multiarray._reconstruct
        if module == "numpy" and name in ("ndarray", "dtype"):
            return getattr(np, name)
        raise ValueError("不支持的 PKL 类型")


def pelvis(pos, quat, q):
    # Instinct 从 torso 沿反向腰关节链定义浮动基座，G1 MJCF 从 pelvis 开始。
    roll = Rotation.from_quat(quat, scalar_first=True) * Rotation.from_euler(
        "y", q[:, [14]]
    )
    pos = pos + roll.apply([0.0039635, 0, -0.044])
    base = (
        roll
        * Rotation.from_euler("x", q[:, [13]])
        * Rotation.from_euler("z", q[:, [12]])
    )
    q[:, 12:15] *= -1
    return np.column_stack((pos, base.as_quat(scalar_first=True), q))


def robot(path, kind):
    target = joint_names(model(kind))
    path = Path(path)
    if path.suffix == ".csv":
        with path.open() as f:
            names = f.readline().strip().split(",")
            if names[:7] != [
                "Frame",
                *[f"root_translate{x}" for x in "XYZ"],
                *[f"root_rotate{x}" for x in "XYZ"],
            ]:
                raise ValueError("G1 CSV 表头错误")
            data = np.loadtxt(f, delimiter=",", ndmin=2)
        if not np.array_equal(data[:, 0], np.arange(len(data))):
            raise ValueError("G1 CSV 帧号不连续")
        quat = Rotation.from_euler("xyz", data[:, 4:7], degrees=True).as_quat(
            scalar_first=True
        )
        q = reorder(data[:, 7:], names[7:], [n + "_dof" for n in target])
        return np.column_stack((data[:, 1:4] / 100, quat, np.deg2rad(q)))
    if path.suffix == ".pkl":
        with path.open("rb") as f:
            a = ArrayReader(f).load()
        return np.column_stack(
            (a["root_pos"], a["root_rot"][:, [3, 0, 1, 2]], a["dof_pos"])
        )
    if path.is_dir():

        def read(name):
            return np.loadtxt(
                path / (name + ".csv"), delimiter=",", skiprows=1, ndmin=2
            )

        return np.column_stack(
            (
                read("body_pos")[:, :3],
                read("body_quat")[:, :4],
                read("joint_pos")[:, ISAAC_TO_G1],
            )
        )
    with np.load(path) as a:
        if kind == "N2":
            q = a["qpos"]
            names = json.loads(a["metadata"].item())["joint_names"]
            q[:, 7:] = reorder(q[:, 7:], names, target)
            return q
        if "joint_names" not in a:
            return np.column_stack(
                (
                    a["body_pos_w"][:, 0],
                    a["body_quat_w"][:, 0],
                    a["joint_pos"][:, ISAAC_TO_G1],
                )
            )
        q = reorder(a["joint_pos"], a["joint_names"].tolist(), target)
        if "root_pos_w" in a:
            return np.column_stack((a["root_pos_w"], a["root_quat_w"], q))
        return pelvis(a["base_pos_w"], a["base_quat_w"], q)


@dataclass
class Skeleton:
    names: list[str]
    parents: np.ndarray
    xyz: np.ndarray


def skeleton(path, times):
    names, parents, offsets, channels, stack = [], [], [], [], []
    cols = 0
    with open(path) as f:
        for line in f:
            parts = line.split()
            if not parts:
                continue
            match parts[0]:
                case "JOINT" | "ROOT":
                    parent = stack[-1] if stack else -1
                    parents.append(parent)
                    stack.append(len(names))
                    names.append(parts[1])
                    offsets.append(None)
                case "End":
                    stack.append(None)
                case "}":
                    stack.pop()
                case "OFFSET" if stack[-1] is not None:
                    offsets[-1] = np.array(parts[1:], float)
                case "CHANNELS":
                    channels.append((cols, parts[2:]))
                    cols += int(parts[1])
                case "MOTION":
                    break
        total = int(next(f).split()[-1])
        fps = round(1 / float(next(f).split()[-1]))
        indices = times * fps
        if indices[0] < 0 or indices[-1] >= total + 0.001:
            raise ValueError("BVH 时间范围与索引不匹配")
        indices = indices.clip(0, total - 1)
        first = int(indices[0])
        count = int(np.ceil(indices[-1])) + 1 - first
        rows = np.loadtxt(f, skiprows=first, max_rows=count, ndmin=2)
    if rows.shape != (count, cols) or not np.isfinite(rows).all():
        raise ValueError("BVH 帧数据无效")
    positions, rotations = {}, {}
    visible = []
    for i, (col, labels) in enumerate(channels):
        p = parents[i]
        if (
            names[i].endswith("End")
            or names[i] in ("Jaw", "LeftEye", "RightEye")
            or (p >= 0 and (p not in positions or names[p].endswith("Hand")))
        ):
            continue
        local = offsets[i]
        if len(labels) == 6 and labels[:3] == ["Xposition", "Yposition", "Zposition"]:
            local = rows[:, col : col + 3]
            col += 3
            labels = labels[3:]
        if len(labels) != 3 or any(not k.endswith("rotation") for k in labels):
            raise ValueError("不支持的 BVH 通道")
        rot = Rotation.from_euler(
            "".join(k[0] for k in labels), rows[:, col : col + 3], degrees=True
        )
        if p < 0:
            positions[i] = local
            rotations[i] = rot
        else:
            positions[i] = positions[p] + rotations[p].apply(local)
            rotations[i] = rotations[p] * rot
        if names[i] != "Root":
            visible.append(i)
    if names[visible[0]] != "Hips":
        raise ValueError("缺少 Hips")
    xyz = np.stack([positions[i] for i in visible], axis=1)[:, :, [0, 2, 1]] * [
        0.01,
        -0.01,
        0.01,
    ]
    indices -= first
    lower = indices.astype(int)
    frac = (indices - lower)[:, None, None]
    xyz = xyz[lower] * (1 - frac) + xyz[np.ceil(indices).astype(int)] * frac
    return Skeleton(
        [names[i] for i in visible],
        np.array([-1] + [visible.index(parents[i]) for i in visible[1:]]),
        xyz,
    )


@dataclass
class Clip:
    entry: Entry
    kind: str
    path: str
    body: Skeleton | None
    qpos: np.ndarray | None

    @property
    def mj_model(self):
        return model(self.kind, self.entry.source == "SONIC")


def load(entry, alternate=False):
    path = entry.alternate if alternate else entry.robot
    kind = "N2" if entry.source == "N2" else "G1"
    q = None
    body = None
    if path:
        q = robot(path, kind).astype(float)
        if (
            q.shape != (entry.frames, model(kind, entry.source == "SONIC").nq)
            or not np.isfinite(q).all()
        ):
            raise ValueError(f"机器人帧数或维度不符 {q.shape}")
        if not np.allclose(np.linalg.norm(q[:, 3:7], axis=1), 1, atol=0.002):
            raise ValueError("根节点四元数无效")
    if entry.human:
        body = skeleton(entry.human, entry.start + np.arange(entry.frames) / entry.fps)
    if q is None and body is None:
        raise ValueError("没有可用的动作数据")
    return Clip(entry, kind, path, body, q)


def align(clip):
    """以首帧朝向为 +X，保留相对位移和原始高度。"""
    q = clip.qpos
    body = clip.body
    if q is not None:
        base = Rotation.from_quat(q[:, 3:7], scalar_first=True)
        yaw = np.arctan2(base[0].as_matrix()[1, 0], base[0].as_matrix()[0, 0])
        rot = Rotation.from_euler("z", -yaw)
        q[:, :2] -= q[0, :2].copy()
        q[:, :3] = rot.apply(q[:, :3])
        q[:, 3:7] = (rot * base).as_quat(scalar_first=True)
        if clip.kind == "N2":
            with np.load(clip.path) as data:
                yaw += json.loads(data["metadata"].item())["world_alignment"][
                    "initial_yaw_rad"
                ]
    else:
        left = (
            body.xyz[0, body.names.index("LeftUpLeg")]
            - body.xyz[0, body.names.index("RightUpLeg")]
        )
        yaw = np.arctan2(-left[0], left[1])
    if body:
        xyz = body.xyz
        xyz[:, :, :2] -= xyz[0, 0, :2].copy()
        body.xyz = xyz @ Rotation.from_euler("z", -yaw).as_matrix().T
    return clip
