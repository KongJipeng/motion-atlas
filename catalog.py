import csv
import json
import math
import os
import re
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
ROOT = (
    Path(os.environ.get("MOTION_ATLAS_DATA", PROJECT / "data")).expanduser().resolve()
)
DEMO = PROJECT / "demo"
SOURCES = {
    "Clips": "Motion Atlas · G1",
    "LAFAN1": "LAFAN1",
    "BONES-SEED": "BONES-SEED · G1",
    "N2": "BONES-SEED · N2",
}


@dataclass(slots=True)
class Entry:
    source: str
    name: str
    category: str
    frames: int
    fps: float
    human: str = ""
    robot: str = ""
    alternate: str = ""
    mirrored: bool = False
    start: float = 0.0
    uid: int = -1

    def brief(self):
        return {
            "id": self.uid,
            "name": self.name,
            "seconds": self.frames / self.fps,
            "category": self.category,
            "human": bool(self.human),
            "robot": bool(self.robot),
            "start": self.start,
            "mirrored": self.mirrored,
            "alternate": bool(self.alternate),
        }


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def optional_records(path):
    if path.is_file():
        yield from records(path)


def local_path(root, value):
    return str((root / value).resolve()) if value else ""


class Catalog:
    def __init__(self, root=DEMO):
        root = Path(root).expanduser().resolve()
        self.items = []
        self.groups = {src: [] for src in SOURCES}

        def add(e):
            if (
                e.frames < 2
                or e.fps <= 0
                or not math.isfinite(e.fps)
                or not (e.human or e.robot)
            ):
                raise ValueError(f"Invalid clip metadata: {e.name}")
            e.uid = len(self.items)
            self.items.append(e)
            self.groups.setdefault(e.source, []).append(e.uid)

        for row in optional_records(root / "clips.csv"):
            add(
                Entry(
                    "Clips",
                    row["name"],
                    row["category"],
                    int(row["frames"]),
                    float(row["fps"]),
                    local_path(root, row["bvh"]),
                    local_path(root, row["robot"]),
                )
            )
        for row in optional_records(root / "lafan1.csv"):
            name = row["name"]
            add(
                Entry(
                    "LAFAN1",
                    name,
                    re.sub(r"\d+_subject\d+$", "", name),
                    int(row["frames"]),
                    float(row["fps"]),
                    local_path(root, row["bvh"]),
                    local_path(root, row["g1_pkl"]),
                    local_path(root, row["g1_instinct_npz"]),
                )
            )
        index = (root / "BONES-SEED/index.csv").resolve()
        for r in optional_records(index):
            add(
                Entry(
                    "BONES-SEED",
                    r["name"],
                    r["category"],
                    int(r["frames"]),
                    float(r["fps"]),
                    str(index.parent / r["bvh"]),
                    str(index.parent / r["g1_csv"]),
                    mirrored=r["mirrored"] == "True",
                )
            )
        folder = (root / "BONES-SEED/N2").resolve()
        windows = folder / "all.json"
        for n in json.loads(windows.read_text()) if windows.is_file() else ():
            add(
                Entry(
                    "N2",
                    Path(n["bvh"]).stem,
                    n["category"],
                    n["frames"],
                    n["fps"],
                    str(index.parent / n["bvh"].removeprefix("../../")),
                    str(folder / n["path"]),
                    mirrored=n["mirrored"],
                    start=n["start_s"],
                )
            )
        for r in optional_records(root / "other_g1.csv"):
            if r["source"] in SOURCES or r["source"].startswith("LAFAN1 "):
                continue
            add(
                Entry(
                    r["source"],
                    r["name"],
                    Path(r["path"]).parent.name,
                    int(r["frames"]),
                    float(r["fps"] or 50),
                    local_path(root, r["human_bvh"]),
                    local_path(root, r["path"]),
                )
            )
        self.groups = {key: ids for key, ids in self.groups.items() if ids}
        if not self.items:
            raise ValueError(
                f"No clips found in {root}. Provide clips.csv or a supported dataset index."
            )
        self.info = {
            s: {
                "label": SOURCES.get(s, s),
                "size": len(ids),
                "categories": sorted({self.items[i].category for i in ids}),
            }
            for s, ids in self.groups.items()
        }

        self.support = {}
        self.hints = {}
        audit = root / "BONES-SEED/environment_audit.csv"
        if audit.is_file() and "BONES-SEED" in self.groups:
            for i, r in zip(self.groups["BONES-SEED"], records(audit), strict=True):
                if self.items[i].name != r["name"] or r["status"] not in (
                    "keep",
                    "review",
                    "exclude",
                ):
                    raise ValueError("筛选结果和 BONES-SEED 索引不匹配")
                self.support[r["name"]] = (
                    r["status"],
                    r["reason"],
                    r["event"] or r["description"] if r["status"] != "keep" else "",
                )
                if r["status"] != "keep":
                    notes = []
                    for key, label in (
                        ("air", "离地"),
                        ("off", "质心偏出支撑区"),
                        ("bent", "低位屈膝"),
                    ):
                        duration = float(r[key + "_s"])
                        start = float(r[key + "_start_s"])
                        if duration >= 0.4:
                            notes.append(
                                f"{label} {start:.2f}–{start + duration:.2f} s"
                            )
                    self.hints[r["name"]] = "　".join(notes)
            for src in ("BONES-SEED", "N2"):
                if src not in self.groups:
                    continue
                self.info[src]["screening"] = Counter(
                    self.support[self.items[i].name][0] for i in self.groups[src]
                )

        self.search = lru_cache(maxsize=8)(self._search)

    def screening(self, entry):
        if entry.source not in ("BONES-SEED", "N2") or not self.support:
            return None
        status, reason, evidence = self.support[entry.name]
        return {
            "status": status,
            "reason": reason,
            "evidence": evidence,
            "timing": self.hints.get(entry.name, "")
            if entry.source == "BONES-SEED"
            else "",
        }

    def _search(self, source, query, category, mirror, support=""):
        terms = query.lower().split()
        hits = []
        for i in self.groups[source]:
            item = self.items[i]
            if support and (
                source not in ("BONES-SEED", "N2")
                or not self.support
                or self.support[item.name][0] != support
            ):
                continue
            if category and item.category != category:
                continue
            if mirror and (mirror == "yes") != item.mirrored:
                continue
            if terms:
                text = item.name.lower() + " " + item.category.lower()
                if source == "N2":
                    text += " " + item.robot.rsplit("/", 1)[-1]
                if not all(term in text for term in terms):
                    continue
            hits.append(i)
        return hits
