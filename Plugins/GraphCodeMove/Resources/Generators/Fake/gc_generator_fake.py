"""GraphCode fake motion generator (protocol 1): a made-up walk for tests, no GPU, numpy only.

Same protocol as a real generator. Its body is a 20-joint humanoid defined below (metres, T-pose rest, facing +Z,
Y up). A request gives a walk that travels forward along +Z at 1.2 m/s: the hips sway and bob, the legs step with each
foot held still on the ground through its contact stretch (two-bone IK), the arms swing. The phase comes from the
seed, so the same request gives the same bytes; sample i uses seed + i.

    python gc_generator_fake.py --port 0 --takes-dir <folder>
    python gc_generator_fake.py --write-generator-json <folder>   writes <folder>/generator.json for this Python, exits

--delay <s> waits that long inside each generate (tests use it to see 409 busy).

Contract 2 (4.5): it takes keys, ends and path. The walk is bent to them (shape_walk): it passes exactly through every
whole-body key and held end frame (root and every turn) and every path point (ground point, and facing when given);
a part key pins the root's place and facing, and puts each named hand or foot at its place and turn (two-bone reach;
a foot's toe follows). The bends blend into the frames around them; a part key's reach fades out over FADE frames.
take.json's "missed" is measured from the written take (gc_keys.measure_missed), so it reads zeros when the fake hit.
"""

import hashlib
import json
import math
import os
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (_HERE, os.path.join(os.path.dirname(_HERE), "Common")):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

from gc_generator_server import DEFAULT_SAMPLES, DEFAULT_SEED, RESERVED_PARTS, GeneratorServer, Refusal, run  # noqa: E402
from gc_keys import (body_arrays, forward_kinematics, ground_facing, measure_missed, pose_mats,  # noqa: E402
                     pose_world)
from gc_take_writer import matrix_quaternions, quaternion_matrices, write_take  # noqa: E402

FAKE_VERSION = "fake-1"
MODEL = "fake-walk-1"
BODY = "gcfake20"
FPS = 30
MAX_FRAMES = 300

# (name, parent index, rest offset from the parent in metres). T-pose: arms along +-X, legs straight down.
JOINTS = [
    ("Hips", -1, (0.0, 1.04, 0.0)),
    ("Spine", 0, (0.0, 0.10, 0.0)),
    ("Spine1", 1, (0.0, 0.12, 0.0)),
    ("Chest", 2, (0.0, 0.13, 0.0)),
    ("Neck", 3, (0.0, 0.15, 0.0)),
    ("Head", 4, (0.0, 0.10, 0.0)),
    ("LeftArm", 3, (0.18, 0.12, 0.0)),
    ("LeftForeArm", 6, (0.28, 0.0, 0.0)),
    ("LeftHand", 7, (0.25, 0.0, 0.0)),
    ("RightArm", 3, (-0.18, 0.12, 0.0)),
    ("RightForeArm", 9, (-0.28, 0.0, 0.0)),
    ("RightHand", 10, (-0.25, 0.0, 0.0)),
    ("LeftUpLeg", 0, (0.09, -0.06, 0.0)),
    ("LeftLeg", 12, (0.0, -0.45, 0.0)),
    ("LeftFoot", 13, (0.0, -0.45, 0.0)),
    ("LeftToeBase", 14, (0.0, -0.06, 0.13)),
    ("RightUpLeg", 0, (-0.09, -0.06, 0.0)),
    ("RightLeg", 16, (0.0, -0.45, 0.0)),
    ("RightFoot", 17, (0.0, -0.45, 0.0)),
    ("RightToeBase", 18, (0.0, -0.06, 0.13)),
]
ROLES = {"root": "Hips", "left_foot": "LeftFoot", "left_toe": "LeftToeBase", "right_foot": "RightFoot",
         "right_toe": "RightToeBase", "left_hand": "LeftHand", "right_hand": "RightHand", "head": "Head",
         "spine": ["Spine", "Spine1", "Chest"]}
CONTACT_PARTS = ["left_heel", "left_toe", "right_heel", "right_toe"]

# Contract 2 (4.5)
MAX_KEYS = 20
MAX_PART_KEYS = 20
PART_JOINTS = ["LeftHand", "RightHand", "LeftFoot", "RightFoot", "Hips"]
# The joints a part key pins, the end first (it alone carries "deg" in missed).
PART_TARGETS = {"LeftHand": ["LeftHand"], "RightHand": ["RightHand"], "LeftFoot": ["LeftFoot", "LeftToeBase"],
                "RightFoot": ["RightFoot", "RightToeBase"], "Hips": ["Hips"]}
# (upper, lower, end, toe or None): the two bones a part key bends to put its end in place.
CHAINS = {"LeftHand": ("LeftArm", "LeftForeArm", "LeftHand", None),
          "RightHand": ("RightArm", "RightForeArm", "RightHand", None),
          "LeftFoot": ("LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase"),
          "RightFoot": ("RightUpLeg", "RightLeg", "RightFoot", "RightToeBase")}
FADE = 15            # frames a part key's reach takes to fade in and out

SPEED = 1.2          # metres per second along +Z
CYCLE = 0.9          # seconds per gait cycle (two steps)
DUTY = 0.6           # share of the cycle a foot is on the ground
LIFT = 0.07          # swing foot height, metres
PELVIS_HEIGHT = 0.92
GOLDEN = 0.6180339887498949

_INDEX = dict((name, i) for i, (name, _, _) in enumerate(JOINTS))


def _rot(axis, angle):
    """[T, 3, 3] rotations about a principal axis ('x', 'y', 'z') by angles [T]."""
    angle = np.asarray(angle, dtype=np.float64)
    c, s = np.cos(angle), np.sin(angle)
    m = np.zeros(angle.shape + (3, 3))
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]
    k = 3 - i - j
    m[..., k, k] = 1.0
    m[..., i, i] = c
    m[..., j, j] = c
    m[..., i, j] = -s
    m[..., j, i] = s
    return m


def _unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def _foot_targets(t, s, x, ankle_height):
    """Ankle place [T, 3] for a foot at gait phase s [T]: still on the ground in stance, an arc in swing."""
    stance = s < DUTY
    u = np.clip((s - DUTY) / (1.0 - DUTY), 0.0, 1.0)
    z_stance = SPEED * (t + (DUTY / 2.0 - s) * CYCLE)
    z_prev = SPEED * (t - (s - DUTY / 2.0) * CYCLE)
    z_swing = z_prev + SPEED * CYCLE * (0.5 - 0.5 * np.cos(math.pi * u))
    z = np.where(stance, z_stance, z_swing)
    y = np.where(stance, ankle_height, ankle_height + LIFT * np.sin(math.pi * u))
    return np.stack([np.full_like(t, x), y, z], axis=-1), stance


def _two_bone(hip, ankle, forward, l1, l2):
    """World turns [T, 3, 3] of thigh and shin reaching hip -> ankle, knee toward `forward`; rest bones point -Y."""
    d_vec = ankle - hip
    d = np.linalg.norm(d_vec, axis=-1)
    if np.any(d > 0.999 * (l1 + l2)):
        raise RuntimeError("the fake walk asked a leg to reach past its length")
    u = d_vec / d[:, None]
    w = _unit(forward - np.sum(forward * u, axis=-1, keepdims=True) * u)
    cos_a = np.clip((l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d), -1.0, 1.0)
    knee = hip + l1 * (cos_a[:, None] * u + np.sqrt(1.0 - cos_a * cos_a)[:, None] * w)
    hinge = _unit(np.cross(w, u))

    def frame(direction):
        ey = -direction
        return np.stack([hinge, ey, np.cross(hinge, ey)], axis=-1)   # columns: local x, y, z in the world

    return frame(_unit(knee - hip)), frame(_unit(ankle - knee))


def make_walk(frames, seed, fps=FPS):
    """(joints, root_places [T,3], local_turns [T,J,4], joint_places [T,J,3], contacts [T,4]) of a forward walk."""
    t = np.arange(frames, dtype=np.float64) / fps
    phase0 = (seed * GOLDEN) % 1.0
    s_left = (t / CYCLE + phase0) % 1.0
    s_right = (s_left + 0.5) % 1.0
    count = len(JOINTS)
    offsets = np.array([o for _, _, o in JOINTS], dtype=np.float64)
    parents = [p for _, p, _ in JOINTS]

    # The root: forward at SPEED, a sway toward the standing foot, a bob, a yaw with the swinging leg.
    root = np.stack([0.02 * np.cos(2 * math.pi * (s_left - 0.3)),
                     PELVIS_HEIGHT + 0.012 * np.cos(4 * math.pi * (s_left - 0.3)),
                     SPEED * t], axis=-1)
    yaw = -0.06 * np.sin(2 * math.pi * (s_left - 0.55))

    world = np.tile(np.eye(3), (frames, count, 1, 1))
    I = _INDEX
    world[:, I["Hips"]] = _rot("y", yaw)
    world[:, I["Spine"]] = _rot("y", 0.5 * yaw)
    world[:, I["Spine1"]] = _rot("y", 0.0 * yaw)
    world[:, I["Chest"]] = _rot("y", -0.3 * yaw)
    chest = world[:, I["Chest"]]
    swing_left = -0.3 * np.cos(2 * math.pi * (s_left - 0.3))
    swing_right = -0.3 * np.cos(2 * math.pi * (s_right - 0.3))
    for side, swing, down, elbow in (("Left", swing_left, -1.25, -0.35), ("Right", swing_right, 1.25, 0.35)):
        arm = chest @ _rot("x", swing) @ _rot("z", np.full(frames, down))
        world[:, I[side + "Arm"]] = arm
        world[:, I[side + "ForeArm"]] = arm @ _rot("y", np.full(frames, elbow))
        world[:, I[side + "Hand"]] = world[:, I[side + "ForeArm"]]

    hips_turn = world[:, I["Hips"]]
    forward = hips_turn @ np.array([0.0, 0.0, 1.0])
    rest_places = np.zeros((count, 3))
    for j in range(count):
        rest_places[j] = offsets[j] + (rest_places[parents[j]] if parents[j] >= 0 else 0.0)
    contacts = np.zeros((frames, 4), dtype=np.int64)
    ankles = {}
    for side, s, col in (("Left", s_left, 0), ("Right", s_right, 2)):
        up, leg, foot = I[side + "UpLeg"], I[side + "Leg"], I[side + "Foot"]
        hip = root + hips_turn @ offsets[up]
        ankle, stance = _foot_targets(t, s, rest_places[foot][0], rest_places[foot][1])
        thigh, shin = _two_bone(hip, ankle, forward, np.linalg.norm(offsets[leg]), np.linalg.norm(offsets[foot]))
        world[:, up], world[:, leg] = thigh, shin
        world[:, foot] = np.eye(3)                     # the foot stays flat and pointing +Z
        world[:, I[side + "ToeBase"]] = np.eye(3)
        contacts[:, col] = contacts[:, col + 1] = stance.astype(np.int64)
        ankles[side] = ankle

    local = np.empty_like(world)
    places = np.zeros((frames, count, 3))
    for j in range(count):
        p = parents[j]
        if p < 0:
            local[:, j] = world[:, j]
            places[:, j] = root
        else:
            local[:, j] = np.swapaxes(world[:, p], -1, -2) @ world[:, j]
            places[:, j] = places[:, p] + world[:, p] @ offsets[j]
    for side in ("Left", "Right"):
        miss = np.max(np.linalg.norm(places[:, I[side + "Foot"]] - ankles[side], axis=-1))
        if miss > 1e-6:
            raise RuntimeError("the fake walk's %s foot missed its target by %.3g m" % (side.lower(), miss))
    turns = matrix_quaternions(local)
    return list(JOINTS), root, turns, places, contacts


# ---- contract 2: bending the walk to keys, held ends and a path -------------------------------------------------

def _plan(anchor_frames, frames, fade=None):
    """For each frame (a, b, u): the value there is the blend of anchor a and anchor b at u (smoothstep), where a
    or b None is no change. Between two anchors it blends them; past the last (or before the first) it holds the
    nearest one, or with `fade` lets it fade out over that many frames (and between anchors further apart than two
    fades, fades each out and back in)."""
    fs = sorted(anchor_frames)
    plan = []
    for t in range(frames):
        left = max([f for f in fs if f <= t] or [None], key=lambda v: -1 if v is None else v)
        right = min([f for f in fs if f >= t] or [None], key=lambda v: frames if v is None else v)
        if left == t:
            plan.append((t, t, 0.0))
        elif left is not None and right is not None and (fade is None or right - left <= 2 * fade):
            plan.append((left, right, (t - left) / float(right - left)))
        elif fade is None:
            near = left if left is not None else right
            plan.append((near, near, 0.0))
        elif left is not None and t - left <= fade:
            plan.append((left, None, (t - left) / float(fade)))
        elif right is not None and right - t <= fade:
            plan.append((None, right, 1.0 - (right - t) / float(fade)))
        else:
            plan.append((None, None, 0.0))
    return plan


def _smooth(u):
    return u * u * (3.0 - 2.0 * u)


def _blend_vectors(anchors, frames, size, fade=None):
    """[frames, size] of anchor vectors {frame: [size]} blended by _plan."""
    out = np.zeros((frames, size))
    if not anchors:
        return out
    zero = np.zeros(size)
    for t, (a, b, u) in enumerate(_plan(anchors.keys(), frames, fade)):
        va = zero if a is None else anchors[a]
        vb = zero if b is None else anchors[b]
        out[t] = va + _smooth(u) * (vb - va)
    return out


def _slerp(qa, qb, u):
    if float(qa @ qb) < 0.0:
        qb = -qb
    c = min(1.0, float(qa @ qb))
    if c > 0.9995:
        q = qa + u * (qb - qa)
    else:
        angle = math.acos(c)
        q = (math.sin((1.0 - u) * angle) * qa + math.sin(u * angle) * qb) / math.sin(angle)
    return q / np.linalg.norm(q)


def _blend_turns(anchors, frames, fade=None):
    """[frames, 3, 3] of anchor turns {frame: 3x3} blended by _plan (slerp; None is no turn)."""
    out = np.tile(np.eye(3), (frames, 1, 1))
    if not anchors:
        return out
    quats = dict((f, matrix_quaternions(m)) for f, m in anchors.items())
    still = np.array([0.0, 0.0, 0.0, 1.0])
    for t, (a, b, u) in enumerate(_plan(anchors.keys(), frames, fade)):
        if a is not None and a == b:
            out[t] = anchors[a]          # exactly the anchor's turn on its own frame
            continue
        qa = still if a is None else quats[a]
        qb = still if b is None else quats[b]
        out[t] = quaternion_matrices(_slerp(qa, qb, _smooth(u)))
    return out


def _turn_between(u, v):
    """The smallest turn taking unit direction u to unit direction v."""
    axis = np.cross(u, v)
    s = float(np.linalg.norm(axis))
    c = float(u @ v)
    if s < 1e-12:
        if c > 0.0:
            return np.eye(3)
        perp = np.cross(u, [1.0, 0.0, 0.0] if abs(u[0]) < 0.9 else [0.0, 1.0, 0.0])
        perp /= np.linalg.norm(perp)
        return 2.0 * np.outer(perp, perp) - np.eye(3)
    k = axis / s
    K = np.array([[0.0, -k[2], k[1]], [k[2], 0.0, -k[0]], [-k[1], k[0], 0.0]])
    return np.eye(3) + s * K + (1.0 - c) * (K @ K)


def _reach(rot, pos, local_f, parents, offsets, a, b, c, target, hint, end_turn):
    """New local turns (La, Lb, Lc) of a two-bone chain a -> b -> c so c sits at `target` with world turn `end_turn`;
    the middle joint bends toward `hint`. A target out of reach is met as near as the bones allow."""
    S = pos[a]
    o_b, o_c = offsets[b], offsets[c]
    l1, l2 = float(np.linalg.norm(o_b)), float(np.linalg.norm(o_c))
    d = target - S
    dist = float(np.linalg.norm(d))
    u = d / dist if dist > 1e-9 else (pos[c] - S) / np.linalg.norm(pos[c] - S)
    dist = min(max(dist, abs(l1 - l2) + 1e-6), l1 + l2 - 1e-6)
    w = None
    for h in (hint, pos[b]):
        v = (h - S) - float((h - S) @ u) * u
        if np.linalg.norm(v) > 1e-6:
            w = v / np.linalg.norm(v)
            break
    if w is None:
        w = np.cross(u, [1.0, 0.0, 0.0] if abs(u[0]) < 0.9 else [0.0, 1.0, 0.0])
        w /= np.linalg.norm(w)
    cos_a = (l1 * l1 + dist * dist - l2 * l2) / (2.0 * l1 * dist)
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    mid = S + l1 * (cos_a * u + sin_a * w)
    end = S + dist * u
    r1 = _turn_between(rot[a] @ o_b / l1, (mid - S) / l1) @ rot[a]
    r2 = r1 @ local_f[b]
    r2 = _turn_between(r2 @ o_c / l2, (end - mid) / l2) @ r2
    return rot[parents[a]].T @ r1, r1.T @ r2, r2.T @ end_turn


def _yaw_to(current, wanted):
    """The turn about +Y taking ground direction `current` [x, z] to `wanted`, as an angle in radians."""
    angle = math.atan2(wanted[0], wanted[1]) - math.atan2(current[0], current[1])
    return (angle + math.pi) % (2.0 * math.pi) - math.pi


def shape_walk(root, turns, request):
    """(root [T,3], turns [T,J,4], places [T,J,3]) of the walk bent to the request's keys, ends and path."""
    names, parents, offsets = body_arrays(JOINTS)
    frames, count = turns.shape[0], len(names)
    root = np.array(root, dtype=np.float64)
    local = quaternion_matrices(turns)
    hips = _INDEX["Hips"]
    forward = np.array([0.0, 0.0, 1.0])

    whole = {}                       # frame -> pose: whole-body keys and every held end frame
    parts = []                       # (frame, key): part keys
    for key in request.get("keys") or []:
        if "joints" in key:
            parts.append((key["frame"], key))
        else:
            whole[key["frame"]] = key
    ends = request.get("ends") or {}
    if "start" in ends:
        for f in range(ends["start"].get("hold", 1)):
            whole[f] = ends["start"]
    if "end" in ends:
        for f in range(frames - ends["end"].get("hold", 1), frames):
            whole[f] = ends["end"]
    mats = dict((id(p), pose_mats(p, names)) for p in list(whole.values()) + [k for _, k in parts])

    # A: whole-body frames set the root and every turn; a part key sets the root and the hips' facing (or the whole
    # hips turn when it names Hips).
    root_anchor = dict((f, np.asarray(p["root"], dtype=np.float64) - root[f]) for f, p in whole.items())
    turn_anchor = [dict() for _ in range(count)]
    for f, p in whole.items():
        for j in range(count):
            turn_anchor[j][f] = mats[id(p)][j] @ local[f, j].T
    for f, key in parts:
        root_anchor[f] = np.asarray(key["root"], dtype=np.float64) - root[f]
        want = mats[id(key)][hips]
        if "Hips" in key["joints"]:
            turn_anchor[hips][f] = want @ local[f, hips].T
        else:
            now, aim = ground_facing(local[f, hips], forward), ground_facing(want, forward)
            angle = 0.0 if now is None or aim is None else _yaw_to(now, aim)
            turn_anchor[hips][f] = _rot("y", angle)
    root = root + _blend_vectors(root_anchor, frames, 3)
    for j in range(count):
        if turn_anchor[j]:
            local[:, j] = np.einsum("tij,tjk->tik", _blend_turns(turn_anchor[j], frames), local[:, j])

    # B: a part key's hand or foot reaches its place and turn; the reach fades out around it.
    reach_anchor = [dict() for _ in range(count)]
    for f, key in parts:
        rot, pos = forward_kinematics(parents, offsets, root[f], local[f])
        want_rot, want_pos = pose_world(key, names, parents, offsets)
        for part in key["joints"]:
            if part not in CHAINS:
                continue
            a, b, c, toe = [None if n is None else _INDEX[n] for n in CHAINS[part]]
            new = _reach(rot, pos, local[f], parents, offsets, a, b, c, want_pos[c], want_pos[b], want_rot[c])
            for j, m in zip((a, b, c), new):
                reach_anchor[j][f] = m @ local[f, j].T
            if toe is not None:
                reach_anchor[toe][f] = mats[id(key)][toe] @ local[f, toe].T
    for j in range(count):
        if reach_anchor[j]:
            for f in whole:
                reach_anchor[j][f] = np.eye(3)
            local[:, j] = np.einsum("tij,tjk->tik", _blend_turns(reach_anchor[j], frames, FADE), local[:, j])

    # C: the path moves the root's ground point (and turns the body about the root for a facing); keyed frames
    # stay where they are.
    path = request.get("path") or []
    if path:
        pinned = set(whole) | set(f for f, _ in parts)
        ground = dict((f, np.zeros(2)) for f in pinned)
        yaw = dict((f, np.zeros(1)) for f in pinned)
        for point in path:
            f = point["frame"]
            if f in pinned:
                continue
            ground[f] = np.asarray(point["at"], dtype=np.float64) - root[f, [0, 2]]
            if "facing" in point:
                now = ground_facing(local[f, hips], forward)
                want = np.asarray(point["facing"], dtype=np.float64)
                yaw[f] = np.array([0.0 if now is None else _yaw_to(now, want / np.linalg.norm(want))])
        root[:, [0, 2]] += _blend_vectors(ground, frames, 2)
        angles = _blend_vectors(yaw, frames, 1)[:, 0]
        local[:, hips] = np.einsum("tij,tjk->tik", _rot("y", angles), local[:, hips])

    places = np.zeros((frames, count, 3))
    for t in range(frames):
        places[t] = forward_kinematics(parents, offsets, root[t], local[t])[1]
    return root, matrix_quaternions(local), places


class FakeGenerator(GeneratorServer):
    """GraphCode fake motion generator: a forward walk for tests (protocol 1)."""

    adapter_version = "0.1.0"

    @classmethod
    def add_arguments(cls, parser):
        parser.add_argument("--delay", type=float, default=0.0, help="seconds to wait inside each generate (tests)")
        parser.add_argument("--no-text", action="store_true",
                            help='report "text": false, as a generator without its text encoder (tests)')
        parser.add_argument("--write-generator-json", metavar="FOLDER",
                            help="write FOLDER/generator.json for this Python and exit")
        parser.add_argument("--input", choices=["text", "video"], default="text",
                            help='"video": take the video request (MOVE-GEN1 V3) instead of a prompt, and answer it with the same walk')

    def video(self):
        return getattr(self.args, "input", "text") == "video"

    def status(self):
        if self.video():
            # MOVE-GEN1 V3 (video-input-design.md a): the video request's parts, no prompt; both cameras.
            return {"generator": "fakevideo", "generator_version": FAKE_VERSION, "adapter_version": self.adapter_version,
                    "model": MODEL, "device": "cpu", "body": BODY, "fps": FPS, "max_frames": MAX_FRAMES, "forward": "+Z",
                    "repeatable": True, "input": "video", "cameras": ["fixed", "moving"],
                    "takes": ["video", "video_sha256", "start", "frames", "person", "camera", "seed", "samples"],
                    "joints": [name for name, _, _ in JOINTS]}
        return {"generator": "fake", "generator_version": FAKE_VERSION, "adapter_version": self.adapter_version,
                "model": MODEL, "device": "cpu", "text_encoder_device": "none", "body": BODY, "fps": FPS,
                "max_frames": MAX_FRAMES, "forward": "+Z", "repeatable": True,
                "text": not getattr(self.args, "no_text", False),
                "takes": ["prompt", "frames", "seed", "samples", "keys", "ends", "path"],
                "max_keys": MAX_KEYS, "max_part_keys": MAX_PART_KEYS, "part_joints": list(PART_JOINTS),
                "joints": [name for name, _, _ in JOINTS]}

    def check_request(self, request, st):
        GeneratorServer.check_request(self, request, st)
        if not self.video():
            return
        # The file's own checks, as the video adapter makes them: it is there, and it is the file the request was made from.
        video = request.get("video")
        if not isinstance(video, str) or not os.path.isabs(video):
            raise Refusal("the request needs 'video', the absolute path of a video file on this machine")
        if not os.path.isfile(video):
            raise Refusal("there is no video file at %s" % video)
        h = hashlib.sha256()
        with open(video, "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
        if h.hexdigest() != request.get("video_sha256"):
            raise Refusal("the video %s changed after the request was made (its SHA-256 is not the request's); build again" % video)

    def generate(self, request, folder):
        if self.args.delay > 0:
            time.sleep(self.args.delay)
        frames = request["frames"]
        seed = request.get("seed", DEFAULT_SEED)
        written = []
        for i in range(request.get("samples", DEFAULT_SAMPLES)):
            joints, root, turns, places, contacts = make_walk(frames, seed + i)
            shaped = any(part in request for part in RESERVED_PARTS)
            if shaped:
                root, turns, places = shape_walk(root, turns, request)
            meta = self.take_meta(request, i)
            meta["roles"] = ROLES
            meta["contacts"] = {"parts": CONTACT_PARTS, "frames": contacts.tolist()}
            meta["missed"] = measure_missed(joints, root, turns, request, PART_TARGETS) if shaped else []
            if self.video():
                # As a video generator says it: the frames the person is followed over, and where the one followed stands on the first frame.
                start = request.get("start", 0)
                meta["source"] = dict(meta.get("source") or {}, tracked_frames=[start, start + request["frames"] - 1],
                                      person={"how": "track 0" if request.get("person") else "the model's own pick",
                                              "at": list(request["person"]) if request.get("person") else [0.5, 0.55]})
            glb, js = write_take(os.path.join(folder, "take_%02d" % i), joints, root, turns, FPS, meta,
                                 joint_places=places)
            written.append({"glb": glb, "json": js})
        return written


def write_generator_json(folder, port=47861, video=False):
    """A generator.json (contract 4.1) for the fake, run by this very Python; returns its path. video: the fake that
    takes the video request (name fakevideo, "input": "video")."""
    folder = os.path.abspath(folder)
    os.makedirs(folder, exist_ok=True)
    body = {
        "contract": 1,
        "name": "fakevideo" if video else "fake",
        "title": "Fake video (tests)" if video else "Fake walk (tests)",
        "port": port,
        "start": {"exe": os.path.abspath(sys.executable),
                  "args": [os.path.abspath(__file__), "--port", str(port),
                           "--takes-dir", os.path.join(folder, "takes")] + (["--input", "video"] if video else []),
                  "cwd": folder,
                  "env": {}},
        "takes_dir": os.path.join(folder, "takes"),
        "installed": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "source": {"repo": "GraphCodeMove/Resources/Generators/Fake", "commit": FAKE_VERSION},
    }
    if video:
        body["input"] = "video"
        body["video_types"] = [".mp4", ".mov"]
    path = os.path.join(folder, "generator.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(body, f, indent=2)
        f.write("\n")
    return path


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--write-generator-json" in argv:
        i = argv.index("--write-generator-json")
        if i + 1 >= len(argv):
            sys.stderr.write("--write-generator-json needs a folder\n")
            return 2
        port = 47861
        if "--port" in argv and argv.index("--port") + 1 < len(argv):
            port = int(argv[argv.index("--port") + 1])
        video = "--input" in argv and argv.index("--input") + 1 < len(argv) and argv[argv.index("--input") + 1] == "video"
        print(write_generator_json(argv[i + 1], port, video))
        return 0
    return run(FakeGenerator, argv)


if __name__ == "__main__":
    sys.exit(main())
