"""GraphCode motion generator: contract 2 helpers (4.5), numpy only.

A request pose ({"root": [x, y, z], "turns": {joint: [x, y, z, w]}}) through a body's forward kinematics, and the take's
"missed" list: the take as written (float32, as the .glb holds it) against the request's poses, keys, held ends and
path, both through the body's forward kinematics.

    missed = measure_missed(joints, root_places, local_turns, request, part_targets, forward=(0, 0, 1))

joints is the take writer's [(name, parent_index, rest_offset_xyz)]. part_targets maps each part joint the generator
takes to the joints whose places a part key on it pins, the end joint first (it alone carries "deg"), e.g.
{"LeftFoot": ["LeftFoot", "LeftToeBase"]}. forward is the body's facing axis in the root joint's rest frame.
"""

import math

import numpy as np

from gc_take_writer import quaternion_matrices


def body_arrays(joints):
    """(names, parents, offsets [J, 3]) of the take writer's joint list."""
    names = [j[0] for j in joints]
    parents = [int(j[1]) for j in joints]
    offsets = np.array([j[2] for j in joints], dtype=np.float64)
    return names, parents, offsets


def forward_kinematics(parents, offsets, root_place, local_mats):
    """(world turns [J, 3, 3], world places [J, 3]) of one frame; parents come before their children or not."""
    count = len(parents)
    rot = np.zeros((count, 3, 3))
    pos = np.zeros((count, 3))
    done = [False] * count

    def solve(j):
        if done[j]:
            return
        p = parents[j]
        if p < 0:
            rot[j] = local_mats[j]
            pos[j] = root_place
        else:
            solve(p)
            rot[j] = rot[p] @ local_mats[j]
            pos[j] = pos[p] + rot[p] @ offsets[j]
        done[j] = True

    for j in range(count):
        solve(j)
    return rot, pos


def pose_mats(pose, names):
    """[J, 3, 3] local turns of a request pose (each quaternion normalised), in body order."""
    q = np.array([pose["turns"][n] for n in names], dtype=np.float64)
    return quaternion_matrices(q / np.linalg.norm(q, axis=-1, keepdims=True))


def pose_world(pose, names, parents, offsets):
    """(world turns, world places) of a request pose."""
    return forward_kinematics(parents, offsets, np.asarray(pose["root"], dtype=np.float64), pose_mats(pose, names))


def turn_angle_deg(a, b):
    """The angle in degrees between two rotation matrices."""
    c = (np.trace(a.T @ b) - 1.0) / 2.0
    return math.degrees(math.acos(max(-1.0, min(1.0, float(c)))))


def ground_facing(root_turn, forward):
    """The unit ground direction [x, z] a root turn faces, or None when it faces straight up or down."""
    f = root_turn @ np.asarray(forward, dtype=np.float64)
    g = np.array([f[0], f[2]])
    n = np.linalg.norm(g)
    return None if n < 1e-9 else g / n


def _r(value):
    return round(float(value), 1) + 0.0


def measure_missed(joints, root_places, local_turns, request, part_targets, forward=(0.0, 0.0, 1.0)):
    """take.json's "missed" (4.5) for a request; [] when it has no keys, ends or path."""
    names, parents, offsets = body_arrays(joints)
    index = dict((n, i) for i, n in enumerate(names))
    root = np.asarray(root_places, dtype=np.float64).astype(np.float32).astype(np.float64)
    turns = np.asarray(local_turns, dtype=np.float64)
    turns = turns / np.linalg.norm(turns, axis=-1, keepdims=True)
    local = quaternion_matrices(turns.astype(np.float32).astype(np.float64))
    offsets32 = offsets.astype(np.float32).astype(np.float64)
    cache = {}

    def take_at(f):
        if f not in cache:
            cache[f] = forward_kinematics(parents, offsets32, root[f], local[f])
        return cache[f]

    def whole(pose, f):
        want_rot, want_pos = pose_world(pose, names, parents, offsets)
        got_rot, got_pos = take_at(f)
        cms = [100.0 * np.linalg.norm(got_pos[j] - want_pos[j]) for j in range(len(names))]
        rows = [{"joint": n, "cm": _r(cms[j]), "deg": _r(turn_angle_deg(got_rot[j], want_rot[j]))}
                for j, n in enumerate(names)]
        return rows, cms

    def summary(entry, rows, cms):
        worst = int(np.argmax(cms))
        entry["mean_cm"] = _r(np.mean(cms))
        entry["max_cm"] = _r(cms[worst])
        entry["max_joint"] = rows[worst]["joint"]
        return entry

    missed = []
    for i, key in enumerate(request.get("keys") or []):
        f = key["frame"]
        if "joints" not in key:
            rows, cms = whole(key, f)
            entry = summary({"part": "keys", "index": i, "frame": f, "joints": "all"}, rows, cms)
            entry["per_joint"] = rows
        else:
            want_rot, want_pos = pose_world(key, names, parents, offsets)
            got_rot, got_pos = take_at(f)
            rows, cms = [], []
            for part in key["joints"]:
                for k, n in enumerate(part_targets.get(part, [part])):
                    j = index[n]
                    cm = 100.0 * np.linalg.norm(got_pos[j] - want_pos[j])
                    row = {"joint": n, "cm": _r(cm)}
                    if k == 0:
                        row["deg"] = _r(turn_angle_deg(got_rot[j], want_rot[j]))
                    rows.append(row)
                    cms.append(cm)
            entry = summary({"part": "keys", "index": i, "frame": f, "joints": list(key["joints"])}, rows, cms)
            entry["per_joint"] = rows
        missed.append(entry)

    frames = int(root.shape[0])
    ends = request.get("ends") or {}
    for side in ("start", "end"):
        if side not in ends:
            continue
        pose = ends[side]
        hold = pose.get("hold", 1)
        span = range(0, hold) if side == "start" else range(frames - hold, frames)
        best = None
        for f in span:
            rows, cms = whole(pose, f)
            if best is None or max(cms) > max(best[1]):
                best = (f, cms, rows)
        f, cms, rows = best
        entry = summary({"part": "ends", "index": side, "frame": f, "joints": "all"}, rows, cms)
        entry["per_joint"] = []          # 4.5's example: an ends entry reports its worst frame's summary only
        missed.append(entry)

    root_joint = parents.index(-1)
    for i, point in enumerate(request.get("path") or []):
        f = point["frame"]
        got_rot, got_pos = take_at(f)
        at = np.asarray(point["at"], dtype=np.float64)
        entry = {"part": "path", "index": i, "frame": f,
                 "cm": _r(100.0 * np.linalg.norm(got_pos[root_joint][[0, 2]] - at))}
        if "facing" in point:
            want = np.asarray(point["facing"], dtype=np.float64)
            want = want / np.linalg.norm(want)
            got = ground_facing(got_rot[root_joint], forward)
            entry["deg"] = 180.0 if got is None else _r(math.degrees(math.acos(max(-1.0, min(1.0, float(got @ want))))))
        missed.append(entry)
    return missed
