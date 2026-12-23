import asyncio
import csv
import json
from types import SimpleNamespace

import mujoco as mj
import numpy as np
import pytest
from PIL import Image

from app import EmptyReview, Viewer, initial_selection
from catalog import DEMO, PROJECT, Catalog, records
from motion import G1_NAMES, align, joint_names, load, reorder
from screen import decide
from support_scan import measure


@pytest.fixture(scope="module")
def catalog():
    return Catalog()


def test_manifest(catalog):
    assert list(catalog.groups) == ["Clips"]
    assert len(catalog.items) == len({e.name for e in catalog.items}) == 10
    entry, frame, filters = initial_selection(catalog, False)
    assert entry.name == "High knees" and frame == 0 and not filters
    assert catalog.search("Clips", "KICK", "Footwork", "") == [2]
    assert catalog.search("Clips", "", "Run", "") == [0, 7]
    with pytest.raises(ValueError, match="environment_audit.csv"):
        initial_selection(catalog, True)


@pytest.mark.parametrize("index", range(10))
def test_pair(catalog, index):
    entry = catalog.items[index]
    clip = align(load(entry))
    assert entry.fps == 30 and entry.frames == 144
    assert clip.body.xyz.shape[0] == entry.frames
    assert np.isfinite(clip.body.xyz).all()
    np.testing.assert_allclose(clip.body.xyz[0, 0, :2], 0, atol=1e-8)
    q = clip.qpos
    m = clip.mj_model
    assert joint_names(m) == G1_NAMES
    assert q.shape == (144, 36)
    np.testing.assert_allclose(q[0, :2], 0, atol=1e-8)
    np.testing.assert_allclose(np.linalg.norm(q[:, 3:7], axis=1), 1, atol=1e-6)
    assert (q[:, 7:] >= m.jnt_range[1:, 0] - 1e-6).all()
    assert (q[:, 7:] <= m.jnt_range[1:, 1] + 1e-6).all()
    assert np.max(np.ptp(q[:, 7:], axis=0)) > 0.2
    data = mj.MjData(m)
    for pose in q[::12]:
        data.qpos[:] = pose
        mj.mj_forward(m, data)
        assert np.isfinite(data.xpos).all()
    assert measure(q)["min_z_m"] >= -0.002


def test_reorder():
    values = np.array([[1, 2, 3]])
    assert reorder(values, ["a", "b", "c"], ["c", "a", "b"]).tolist() == [[3, 1, 2]]
    with pytest.raises(ValueError):
        reorder(values, ["a", "a", "c"], ["a", "b", "c"])


@pytest.mark.parametrize("blank", ["robot", "bvh"])
def test_manifest_relative_paths(tmp_path, monkeypatch, blank):
    row = next(records(DEMO / "clips.csv"))
    row[blank] = ""
    for field in ("robot", "bvh"):
        if row[field]:
            (tmp_path / row[field]).write_bytes((DEMO / row[field]).read_bytes())
    with (tmp_path / "clips.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        w.writeheader()
        w.writerow(row)
    monkeypatch.chdir(tmp_path.parent)
    clip = align(load(Catalog(tmp_path).items[0]))
    assert (clip.body is None) == (blank == "bvh")
    assert (clip.qpos is None) == (blank == "robot")


def test_review_filter(tmp_path):
    bones = tmp_path / "BONES-SEED"
    bones.mkdir()
    (bones / "index.csv").write_text(
        "name,category,frames,fps,bvh,g1_csv,mirrored\na,test,12,120,a.bvh,a.csv,False\nb,test,12,120,b.bvh,b.csv,False\n"
    )
    audit = bones / "environment_audit.csv"
    data = "name,status,reason,event,description,air_s,air_start_s,off_s,off_start_s,bent_s,bent_start_s\na,keep,flat,,,0,0,0,0,0,0\nb,review,seat,,,0,0,0,0,1,0\n"
    audit.write_text(data)
    c = Catalog(tmp_path)
    entry, frame, filters = initial_selection(c, True)
    assert entry.name == "b" and frame == 0
    result = asyncio.run(
        Viewer.query(
            SimpleNamespace(catalog=c, entry=entry), SimpleNamespace(query=filters)
        )
    )
    payload = json.loads(result.body)
    assert payload["total"] == 1 and payload["items"][0]["name"] == "b"
    audit.write_text(data.replace("b,review", "b,exclude"))
    with pytest.raises(EmptyReview):
        initial_selection(Catalog(tmp_path), True)


def test_support_rules():
    record = {
        "content_name": "sample",
        "content_props": "ladder",
        "content_body_position": "",
        "content_type_of_movement": "",
        "content_technical_description": "",
    }
    assert decide(record, {}, ("", "")).status == "exclude"
    record.update(content_props="cup", content_name="pick_up")
    assert (
        decide(
            record, {"air_s": 0, "hover_s": 0, "bent_s": 0, "off_s": 0}, ("", "")
        ).status
        == "keep"
    )


@pytest.mark.parametrize("name", ["comparison", "views", "loop"])
def test_animations(name):
    with Image.open(PROJECT / "docs" / (name + ".gif")) as animation:
        assert animation.n_frames >= 60
        assert animation.info["loop"] == 0
        assert animation.size == (900, 548)
        first = np.array(animation.convert("RGB"))
        animation.seek(animation.n_frames // 2)
        assert (
            np.mean(np.abs(np.array(animation.convert("RGB"), dtype=float) - first)) > 1
        )
