"""为 BONES-SEED 生成平地常规训练清单，保留完整源索引。"""

import csv
import json
import re
from collections import Counter
from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from catalog import records
from motion import skeleton
from support_scan import BONES, INDEX, RATE, geometry, signature

METADATA = BONES / "metadata/seed_metadata_v004.csv"
TEMPORAL = BONES / "metadata/seed_metadata_v002_temporal_labels.jsonl"
FILES = {
    "keep": "flat_ground.csv",
    "exclude": "environment_required.csv",
    "review": "environment_review.csv",
}
AUDIT = "environment_audit.csv"
DECISIONS = BONES / "environment_decisions.csv"
SUMMARY = "environment_summary.json"
PRIORITY = {"keep": 0, "review": 1, "exclude": 2}
REASONS = {
    "reviewed_keep": "复核后纳入常规平地",
    "reviewed_exclude": "复核后列为依赖环境",
    "ladder": "梯子承重或沿梯滑降",
    "stairs": "上下楼梯或沿台阶滑降",
    "level": "上下高台、跳上箱体或从高处落下",
    "edge": "边缘行走时出现持续抬高的支撑面",
    "edge_check": "沿边缘平衡，支撑面高度变化不明确",
    "vault": "借助手撑障碍物翻越",
    "box_support": "借助箱体承托手脚完成训练动作",
    "suspension": "悬空姿态或游泳，地面无法提供对应支撑",
    "wall_impulse": "踩墙或借墙反弹",
    "seat": "坐卧在家具上或从座椅起身",
    "seat_pose": "坐姿标注与人体骨盆悬高、双脚前移的姿态相符",
    "seat_check": "疑似借座面支撑，动作说明和轨迹证据不足",
    "floor_pose": "坐到地面或跪坐，无额外坐具证据",
    "load": "大物体提供反力，低速时质心持续偏出支撑范围",
    "aid": "借助拐杖起身或移动时出现支撑缺口",
    "aid_check": "使用拐杖，无法确定是否承重",
    "wall_lean": "按常规训练规则排除靠墙姿态及其过渡动作",
    "crutch_walk": "按常规训练规则排除单拐或双拐行走及其过渡动作",
    "load_check": "有用力推顶的描述，反力大小不明",
    "box_check": "涉及高台，具体承重方式不明",
    "air_check": "持续离地或悬停，可能是高度基准或重定向问题",
    "balance_check": "低速时质心长时间超出支撑范围，需区分外力与重定向误差",
    "free_jump": "无手支撑跨跳，短暂腾空",
    "manipulation": "涉及物品或场景，未见额外身体支撑证据",
    "ground": "未发现依赖额外支撑的证据",
}

SEAT_EVENT = re.compile(
    r"\b(?:sitting|sits|seated|bench|chair|sunbed)\b", re.IGNORECASE
)
AID_EVENT = re.compile(
    r"\b(?:lean\w* (?:on|against|onto)|support\w*|using .{0,25}crutch\w* to)\b",
    re.IGNORECASE,
)
SEAT_DESCRIPTION = re.compile(r"\b(?:sitting|seated|sits|sit down|sit on)\b")


@dataclass(frozen=True, slots=True)
class Decision:
    status: str
    rule: str
    event: str = ""


def decide(r, g, events):
    action = r["content_name"].removesuffix("_M").lower()
    props = r["content_props"].lower()
    body = r["content_body_position"].lower()
    movement = r["content_type_of_movement"].lower()
    tech = r["content_technical_description"].lower()
    seat_event, aid_event = events
    if (
        props == "ladder"
        or "standing on ladder" in body
        or "climbing ladder" in movement
    ):
        return Decision("exclude", "ladder")
    if props == "stairs" or "climbing stairs" in movement:
        return Decision("exclude", "stairs")
    if action.startswith(("hook_jump_off_wall", "flip_from_wall")):
        return Decision("exclude", "wall_impulse")
    if props == "edge":
        if g["raised_s"] >= 0.6 and g["max_z_m"] >= 0.08:
            return Decision("exclude", "edge")
        return Decision("review", "edge_check")
    if (
        action.startswith(("jump_to_shoulder_roll", "fall_from_"))
        and "scaffolding" in props
    ):
        return Decision("exclude", "level")
    if "cm box" in props or "climbing box" in movement:
        if (
            "climbing box" in movement
            or action.startswith(
                ("jump_off_", "jump_on_", "jump_from_box", "box_jump_")
            )
            or "choreography" in action
            or "walking onto a 50 cm box" in tech
        ):
            return Decision("exclude", "level")
        if action in ("box_hspu", "box_dips"):
            return Decision("exclude", "box_support")
        if "vault" in tech or "hand on obstacle" in tech:
            return Decision("exclude", "vault")
        if "hovering" in tech or action.startswith(("swimming_", "flying_")):
            return Decision("exclude", "suspension")
        if not action.startswith(
            ("ib_jump_over_obstacle", "jump_over_obstacle_no_hand", "flap_wings")
        ):
            return Decision("review", "box_check")
    if "crutch" in props:
        if (
            "walk" in action.split("_")
            or "walking" in movement
            or re.search(r"\bwalk(?:s|ing)?\b", tech)
        ):
            return Decision("exclude", "crutch_walk", aid_event)
        if "sit_down" in action:
            return Decision("exclude", "seat", seat_event)
        if "_get_up" in action or "_rise_up" in action or g["off_s"] >= 0.5:
            return Decision("exclude", "aid", aid_event)
        if not ("_take_" in action or "_put_away_" in action) or aid_event:
            return Decision("review", "aid_check", aid_event)
    explicit_seat = bool(SEAT_DESCRIPTION.search(tech)) or "sitting" in body
    if (
        "sunbed" in props
        or "sitting on chair" in body
        or (("chair" in props or "bench" in props) and explicit_seat)
    ):
        return Decision("exclude", "seat", seat_event)
    floor_seat = (
        "floor" in body
        or "heels" in body
        or "on the floor" in tech
        or bool(
            re.search(r"\bon (?:the )?(?:ground|floor)\b", seat_event, re.IGNORECASE)
        )
    )
    if floor_seat and explicit_seat and g["min_z_m"] < -0.07 and g["air_s"] < 0.8:
        return Decision("keep", "floor_pose", seat_event)
    if (
        not floor_seat
        and g["bent_s"] >= 1
        and (
            (
                seat_event
                and (
                    explicit_seat
                    or "chair" in props
                    or "sits" in tech
                    or "chair" in seat_event.lower()
                )
            )
            or "sitting at a table" in tech
        )
    ):
        return Decision("exclude", "seat_pose", seat_event)
    if (
        "wall_leaning" in action
        or "leaning on wall" in body
        or "leaning against a wall" in tech
    ):
        return Decision("exclude", "wall_lean")
    if props == "big obstacle" and action.startswith(("push_obstacle", "side_lift")):
        if g["off_s"] >= 0.45:
            return Decision("exclude", "load")
        return Decision("review", "load_check")
    if g["air_s"] >= 0.8 or g["hover_s"] >= 0.45:
        return Decision("review", "air_check")
    if g["off_s"] >= 1 and "handstand" not in action and not floor_seat:
        return Decision("review", "balance_check")
    if "jump_over_obstacle" in action:
        return Decision("keep", "free_jump")
    if (
        "pick_up" in action
        or "object manipulation" in movement
        or props not in ("0", "", "foam pad", "safety pad")
    ):
        return Decision("keep", "manipulation")
    return Decision("keep", "ground")


def seat_measurements(body):
    hip, lf, rf = (
        body.xyz[:, body.names.index(n)] for n in ("Hips", "LeftFoot", "RightFoot")
    )
    z = hip[:, 2]
    offset = np.linalg.norm((hip - (lf + rf) / 2)[:, :2], axis=1)
    # 连续两秒内高度近似不变且髋部远离足中点，作为待查坐姿的佐证。
    duration = min(20, len(z))
    windows = np.lib.stride_tricks.sliding_window_view
    heights = windows(z, duration)
    separations = windows(offset, duration)
    match = (
        (heights.min(axis=1) > 0.41)
        & (heights.max(axis=1) < 0.73)
        & (np.std(heights, axis=1) < 0.026)
        & (np.median(separations, axis=1) > 0.24)
    )
    return {
        "hip_low_m": round(float(z.min()), 4),
        "hip_median_m": round(float(np.median(z)), 4),
        "hip_foot_offset_m": round(float(np.median(offset)), 4),
        "seat_at_s": float(match.argmax() / 10)
        if duration >= 10 and match.any()
        else "",
    }


def check_human(row, meta, d, g):
    g.update(
        dict.fromkeys(
            ("hip_low_m", "hip_median_m", "hip_foot_offset_m", "seat_at_s"), ""
        )
    )
    if d.rule != "seat_pose" and not (
        d.rule in ("balance_check", "ground", "manipulation")
        and (
            g["seated_s"] >= 0.25
            or (g["max_gap_m"] >= 0.18 and g["bent_s"] >= 0.1)
            or (
                meta["content_body_position"] == "crouching"
                and "dancing" in meta["content_type_of_movement"]
            )
        )
    ):
        return d
    ticks = np.arange(0, int(row["frames"]), 12) / 120
    g.update(seat_measurements(skeleton(INDEX.parent / row["bvh"], ticks)))
    if d.rule == "seat_pose":
        if g["hip_low_m"] < 0.26 and "chair" not in d.event.lower():
            return Decision("keep", "floor_pose", d.event)
        if g["seat_at_s"] == "":
            return Decision("review", "seat_check", d.event)
    elif g["seat_at_s"] != "":
        return Decision("review", "seat_check", d.event)
    return d


def evidence(pattern, events):
    for e in events:
        if pattern.search(e["description"]):
            return f"{e['start_time']}-{e['end_time']}s {e['description']}"
    return ""


def event_index():
    result = {}
    with TEMPORAL.open() as f:
        for line in f:
            r = json.loads(line)

            name = r["filename"]
            if name in result:
                raise ValueError(f"重复的分段标注 {name}")
            result[name] = (
                evidence(SEAT_EVENT, r["events"]),
                evidence(AID_EVENT, r["events"]),
            )
    return result


def pair_key(r):
    if r["mirrored"] == "True":
        if not r["name"].endswith("_M"):
            raise ValueError("镜像后缀不一致")
        return r["name"][:-2]
    return r["name"]


def reviewed_pairs(path=DECISIONS):
    decisions = {}
    if path.is_file():
        for row in records(path):
            name, status = row["name"], row["status"]
            if name in decisions or status not in ("keep", "exclude"):
                raise ValueError(f"复核决定重复或分类无效 {name}")
            decisions[name] = status, row["keyword"]
    return decisions


def evaluate():
    events = event_index()
    results = {}
    pairs = {}
    for row, meta, (name, g) in zip(
        records(INDEX), records(METADATA), geometry(), strict=True
    ):
        if not (
            row["name"] == meta["filename"] == name
            and name not in results
            and row["mirrored"] == meta["is_mirror"]
            and row["frames"] == meta["move_duration_frames"]
            and row["g1_csv"] == "raw/" + meta["move_g1_path"]
            and row["bvh"] == "raw/" + meta["move_soma_uniform_path"]
        ):
            raise ValueError(f"索引、标注和轨迹未对齐 {name}")
        d = decide(meta, g, events.pop(name))
        d = check_human(row, meta, d, g)
        key = pair_key(row)
        results[name] = (
            d,
            g,
            meta["content_props"],
            meta["content_body_position"],
            meta["content_technical_description"],
        )
        if key not in pairs or PRIORITY[d.status] > PRIORITY[pairs[key][0].status]:
            pairs[key] = (d, name)
    if events or pairs.keys() - results.keys():
        raise ValueError("存在未匹配的分段标注或镜像")
    return results, pairs


def export():
    results, pairs = evaluate()
    reviewed = reviewed_pairs()
    if reviewed.keys() - pairs.keys():
        raise ValueError("复核记录包含索引中不存在的原片")
    counts = Counter(dict.fromkeys(FILES, 0))
    rules = Counter()
    frames = counts.copy()
    n2 = counts.copy()
    inherited = 0
    with TemporaryDirectory(dir=BONES) as tmp:
        stage = Path(tmp)
        with ExitStack() as stack:

            def writer(file, keys):
                f = stack.enter_context(
                    (stage / file).open("w", newline="", encoding="utf-8")
                )
                w = csv.DictWriter(f, fieldnames=keys)
                w.writeheader()
                return w

            fields = list(next(records(INDEX)))
            subsets = {k: writer(name, fields) for k, name in FILES.items()}
            audit = writer(
                AUDIT,
                [
                    "name",
                    "status",
                    "rule",
                    "reason",
                    "evidence_from",
                    "own_rule",
                    "action",
                    "props",
                    "body_position",
                    "description",
                    "event",
                    *next(iter(results.values()))[1],
                ],
            )
            for row in records(INDEX):
                name = row["name"]
                own, g, props, position, desc = results[name]
                key = pair_key(row)
                d, origin = pairs[key]
                if own == d:
                    origin = name
                elif own.status == d.status:
                    d, origin = own, name
                else:
                    inherited += 1
                reason = REASONS[d.rule]
                if d.status == "review" and key in reviewed:
                    status, keyword = reviewed[key]
                    d = Decision(status, f"reviewed_{status}", d.event)
                    reason = REASONS[d.rule] + (f"（{keyword}）" if keyword else "")
                counts[d.status] += 1
                frames[d.status] += int(row["frames"])
                rules[d.rule] += 1
                if row["n2_window_ids"]:
                    n2[d.status] += len(row["n2_window_ids"].split("|"))
                subsets[d.status].writerow(row)
                audit.writerow(
                    {
                        "name": name,
                        "status": d.status,
                        "rule": d.rule,
                        "reason": reason,
                        "evidence_from": origin,
                        "own_rule": own.rule,
                        "action": row["action"],
                        "props": props,
                        "body_position": position,
                        "description": desc,
                        "event": d.event,
                        **g,
                    }
                )
        summary = {
            "scan_signature": signature(),
            "sample_hz": RATE,
            "human_rechecks": sum(x[1]["hip_low_m"] != "" for x in results.values()),
            "clips": len(results),
            "groups": len(pairs),
            "inherited": inherited,
            "counts": counts,
            "hours": {k: round(v / 120 / 3600, 4) for k, v in frames.items()},
            "linked_n2_windows": n2,
            "rules": rules,
        }
        (stage / SUMMARY).write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
        )
        for filename in [*FILES.values(), AUDIT, SUMMARY]:
            (stage / filename).replace(BONES / filename)
    return summary


if __name__ == "__main__":
    print(json.dumps(export(), ensure_ascii=False, indent=2))
