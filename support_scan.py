"""批量测量 BONES-SEED 官方 G1 轨迹相对水平地面的支撑情况。"""

import argparse
import csv
import hashlib
import multiprocessing as mp
from functools import lru_cache
from pathlib import Path

import mujoco as mj
import numpy as np

from catalog import ROOT, records
from motion import MODELS, model, robot

BONES = ROOT / "BONES-SEED"
INDEX = (BONES / "index.csv").resolve()
CACHE = Path(__file__).parent / ".cache" / "g1_support.csv"
STRIDE = 6
RATE = 120 // STRIDE
ANGLES = np.arange(16) * 2 * np.pi / 16
DIRECTIONS = np.stack((np.cos(ANGLES), np.sin(ANGLES)), axis=0)


def signature():
    h = hashlib.sha256()
    for path in (
        INDEX,
        MODELS["G1"],
        Path(__file__),
        Path(__file__).with_name("motion.py"),
    ):
        h.update(path.read_bytes())
    return h.hexdigest()


@lru_cache
def context():
    m = model("G1")
    geoms = np.flatnonzero(m.geom_group == 3)
    if not set(m.geom_type[geoms]) <= {
        int(mj.mjtGeom.mjGEOM_CAPSULE),
        int(mj.mjtGeom.mjGEOM_SPHERE),
    }:
        raise ValueError("G1 碰撞几何必须是球或胶囊")
    return m, mj.MjData(m), geoms


def longest(mask):
    edges = np.diff(np.r_[0, mask, 0])
    starts = np.flatnonzero(edges == 1)
    if not len(starts):
        return 0.0, 0.0
    lengths = np.flatnonzero(edges == -1) - starts
    i = lengths.argmax()
    return float(lengths[i] / RATE), float(starts[i] / RATE)


def measure(q):
    m, d, ids = context()
    com = np.empty((len(q), 3))
    centers = np.empty((len(q), m.ngeom, 3))
    axes = np.empty_like(centers)
    for i, pose in enumerate(q):
        d.qpos[:] = pose
        mj.mj_fwdPosition(m, d)
        com[i] = d.subtree_com[0]
        centers[i] = d.geom_xpos
        axes[i] = d.geom_xmat[:, 2::3]
    vectors = axes[:, ids] * m.geom_size[ids, 1, None]
    ends = np.concatenate(
        (centers[:, ids] - vectors, centers[:, ids] + vectors), axis=1
    )
    radii = np.tile(m.geom_size[ids, 0], 2)
    clearance = ends[:, :, 2] - radii
    floor = clearance.min(axis=1)
    # 将近地胶囊端球投影到 16 个方向，近似测量质心到支撑区的水平距离。
    frames, points = np.where(clearance <= 0.07)
    reach = (ends[frames, points, :2] - com[frames, :2]) @ DIRECTIONS + radii[
        points, None
    ]
    extent = np.full((len(q), len(ANGLES)), -np.inf)
    np.maximum.at(extent, frames, reach)
    gap = -extent.min(axis=1)
    gap[~np.isfinite(gap)] = 0.0
    velocity = np.gradient(com, axis=0) * RATE if len(q) > 1 else np.zeros_like(com)
    quiet = np.linalg.norm(velocity, axis=1) < 0.35
    left, right = (
        m.jnt_qposadr[m.joint(side + "_knee_joint").id] for side in ("left", "right")
    )
    bent = (
        quiet
        & (q[:, 2] > 0.29)
        & (q[:, 2] < 0.61)
        & (q[:, left] > 1)
        & (q[:, right] > 1)
    )
    metrics = {
        "min_z_m": round(float(floor.min()), 4),
        "max_z_m": round(float(floor.max()), 4),
        "max_gap_m": round(float(np.maximum(gap[quiet], 0).max(initial=0)), 4),
    }
    for label, mask in {
        "air": floor > 0.12,
        "hover": (floor > 0.12) & (np.abs(velocity[:, 2]) < 0.42),
        "off": (gap > 0.10) & quiet,
        "seated": (gap > 0.06) & bent,
        "bent": bent,
        "raised": (floor > 0.06) & (np.abs(velocity[:, 2]) < 0.42),
    }.items():
        metrics[label + "_s"], metrics[label + "_start_s"] = longest(mask)
    return metrics


def worker(item):
    name, filename, frames = item
    q = robot(INDEX.parent / filename, "G1")
    if q.shape != (frames, 36) or not np.isfinite(q).all():
        raise ValueError(f"{name} G1 帧数或数值有误")
    return {"name": name, **measure(q[::STRIDE])}


def jobs():
    for row in records(INDEX):
        if float(row["fps"]) != 120:
            raise ValueError("要求 120 Hz 原始 CSV")
        yield row["name"], row["g1_csv"], int(row["frames"])


def scan(processes):
    CACHE.parent.mkdir(exist_ok=True)
    tmp = CACHE.with_suffix(".tmp")
    with (
        tmp.open("w", newline="") as out,
        mp.get_context("spawn").Pool(processes) as pool,
    ):
        out.write(signature() + "\n")
        for i, r in enumerate(pool.imap(worker, jobs(), chunksize=32), 1):
            if i == 1:
                writer = csv.DictWriter(out, fieldnames=list(r))
                writer.writeheader()
            writer.writerow(r)
            if i % 5000 == 0:
                out.flush()
                print(i, flush=True)
    tmp.replace(CACHE)
    print("Completed", i, flush=True)


def geometry():
    with CACHE.open() as f:
        if f.readline().strip() != signature():
            raise ValueError("索引、模型或测量代码已变化，请重新执行 support_scan.py")
        for r in csv.DictReader(f):
            name = r.pop("name")
            yield name, {k: float(v) for k, v in r.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=12)
    scan(parser.parse_args().workers)
