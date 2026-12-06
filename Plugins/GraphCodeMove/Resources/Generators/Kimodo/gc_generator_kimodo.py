"""GraphCode motion generator adapter for Kimodo (NVIDIA), protocol 1, contract 1 (text to motion).

Run with the Python of the Kimodo install (its own venv), never another:

    <kimodo>\\venv\\Scripts\\python.exe gc_generator_kimodo.py --port 47860 --takes-dir <folder>
        [--model Kimodo-SOMA-RP-v1.2] [--steps 100] [--post-processing on|off] [--device auto|cuda|cpu]

The model is loaded once, on a background thread after the port is bound (status "loading" until then), warmed up
with one short motion, and kept in memory: every request after that runs on the warm model.

Text encoder. Kimodo turns words into a 4096-number embedding with a Llama-3 based encoder (LLM2Vec), which is gated
on Hugging Face. When its files are in the local cache, or in TEXT_ENCODERS_DIR (the three repositories side by side,
Kimodo's own layout; TEXT_ENCODER_DEVICE=cpu keeps it off the GPU at about 16 GB of RAM), it is loaded in this
process (never Kimodo's network service: that one listens on 0.0.0.0). When they are not, the model is loaded with an encoder that gives zeros, which is what
Kimodo itself gives an empty prompt; status then says "text": false, an empty prompt still makes a motion, and a
prompt with words is refused with one sentence. Nothing here downloads: HF_HUB_OFFLINE is 1 unless the caller set it.

Post-processing (Kimodo's foot-skate clean-up) needs its compiled motion_correction module, which an install made
without a C++ compiler lacks; then the adapter runs with post-processing off and status says why
("post_processing": false, "post_processing_note").

Contract 2 (4.5): `keys`, `ends` and `path` become Kimodo's own constraints (fullbody, end-effector, root2d) on its
single-prompt route; `missed` in take.json is measured from the take as written against each requested pose.

Output: Kimodo's 77-joint SOMA body ("somaskel77"), 30 fps, glTF space (metres, +Y up), facing +Z at frame 0.
Each sample i is seeded with seed + i through Kimodo's own seed_everything, the same call its command line makes.
"""

import os
import sys
import time
import traceback

_HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (_HERE, os.path.join(os.path.dirname(_HERE), "Common")):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

from gc_generator_server import DEFAULT_SAMPLES, DEFAULT_SEED, GeneratorServer, Refusal, run  # noqa: E402
from gc_take_writer import matrix_quaternions, quaternion_matrices, write_take  # noqa: E402

ADAPTER_VERSION = "0.2.0"
TAKES = ["prompt", "frames", "seed", "samples", "keys", "ends", "path"]
CONTRACT2_PARTS = ("keys", "ends", "path")
# Contract 2 limits (4.5): Kimodo's docs ask for "less than 20" constrained frames per type, root paths excepted
# (docs/source/key_concepts/limitations.md:14, 19); the lead ruled 20 taken, 21 refused.
MAX_KEYS = 20
MAX_PART_KEYS = 20
# The ends Kimodo's end-effector constraint takes (skeleton/base.py:147).
PART_JOINTS = ["LeftHand", "RightHand", "LeftFoot", "RightFoot", "Hips"]
HOLD_PARTS = ["LeftHand", "RightHand", "LeftFoot", "RightFoot"]   # a held end keeps both hands and feet turned
UNIT_TOLERANCE = 1e-3
GENERATOR = "kimodo"
DEFAULT_MODEL = "Kimodo-SOMA-RP-v1.2"
FPS = 30
MAX_FRAMES = 301                 # 10 s at 30 fps: (301 - 1) / 30
FORWARD = "+Z"                   # kimodo_model.py:429-430: first_heading_angle defaults to 0, "facing +Z"
NO_TEXT_SENTENCE = ("This Kimodo install has no text encoder yet: finish its setup (Hugging Face access) to use "
                    "words; an empty prompt still makes a motion.")

# Kimodo's foot_contacts on the 77-joint body has six columns (skeleton/definitions.py:276-281, output_to_SOMASkeleton77):
# [left heel, left toe, left toe end, right heel, right toe, right toe end]; the two toe-end columns are copies of the
# toe columns. Contract parts, in order, from columns:
CONTACT_PARTS = ["left_heel", "left_toe", "right_heel", "right_toe"]
CONTACT_COLUMNS = [0, 1, 3, 4]

# The text encoder's repositories (kimodo/model/load_model.py:23-34): the Llama base and the two LLM2Vec adapters.
ENCODER_REPOS = ["meta-llama/Meta-Llama-3-8B-Instruct",
                 "McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp",
                 "McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp-supervised"]


class _NoTextEncoder(object):
    """Stands in for the text encoder when it is not installed: zeros, as Kimodo gives an empty prompt."""

    def __init__(self, torch):
        self._torch = torch
        self.device = "cpu"
        self.dtype = torch.float

    def to(self, *args, **kwargs):
        return self

    def eval(self):
        return self

    def __call__(self, texts):
        if isinstance(texts, str):
            texts = [texts]
        return self._torch.zeros(len(texts), 1, 4096), [0] * len(texts)


def _git_commit(repo):
    """The commit a git checkout is at, read from its .git folder without running git; None if unknown."""
    git = os.path.join(repo, ".git")
    if os.path.isfile(git):                                   # a worktree: "gitdir: <path>"
        with open(git, encoding="utf-8") as f:
            line = f.read().strip()
        if line.startswith("gitdir:"):
            git = os.path.join(repo, line[7:].strip())
    head_path = os.path.join(git, "HEAD")
    if not os.path.isfile(head_path):
        return None
    with open(head_path, encoding="utf-8") as f:
        head = f.read().strip()
    if not head.startswith("ref:"):
        return head if len(head) >= 7 else None
    ref = head[4:].strip()
    ref_path = os.path.join(git, *ref.split("/"))
    if os.path.isfile(ref_path):
        with open(ref_path, encoding="utf-8") as f:
            return f.read().strip() or None
    packed = os.path.join(git, "packed-refs")
    if os.path.isfile(packed):
        with open(packed, encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split(" ")
                if len(parts) == 2 and parts[1] == ref:
                    return parts[0]
    return None


def _installed_commit():
    """Kimodo's installed commit: its checkout's .git (the install is editable), else generator.json's source.commit
    beside this script or in the working folder, else "unknown"."""
    try:
        import importlib.util
        spec = importlib.util.find_spec("kimodo")
        if spec is not None and spec.origin:
            commit = _git_commit(os.path.dirname(os.path.dirname(os.path.abspath(spec.origin))))
            if commit:
                return commit
    except Exception:
        pass
    import json
    for folder in (_HERE, os.getcwd()):
        path = os.path.join(folder, "generator.json")
        try:
            with open(path, encoding="utf-8") as f:
                commit = (json.load(f).get("source") or {}).get("commit")
            if isinstance(commit, str) and commit:
                return commit
        except (OSError, ValueError, AttributeError):
            continue
    return "unknown"


def _encoder_files_present():
    """(True, "") when every text encoder repository is in the local Hugging Face cache (or TEXT_ENCODERS_DIR),
    else (False, why). Only looks; never downloads."""
    local_dir = os.environ.get("TEXT_ENCODERS_DIR")
    if local_dir:
        missing = [r for r in ENCODER_REPOS if not os.path.isfile(os.path.join(local_dir, r, "config.json"))
                   and not os.path.isfile(os.path.join(local_dir, r, "adapter_config.json"))]
        return (not missing, "not in TEXT_ENCODERS_DIR: " + ", ".join(missing) if missing else "")
    try:
        from huggingface_hub import try_to_load_from_cache
    except Exception as exc:
        return False, "huggingface_hub is missing (%s)" % exc
    cache_dir = os.environ.get("HUGGINGFACE_CACHE_DIR") or None
    missing = []
    for repo in ENCODER_REPOS:
        found = False
        for name in ("config.json", "adapter_config.json"):
            hit = try_to_load_from_cache(repo, name, cache_dir=cache_dir)
            if isinstance(hit, str) and os.path.isfile(hit):
                found = True
                break
        if not found:
            missing.append(repo)
    return (not missing, "not in the Hugging Face cache: " + ", ".join(missing) if missing else "")


def skeleton_joints(skeleton):
    """[(name, parent, rest offset)] of a Kimodo skeleton, the root's offset standing its lowest joint on y = 0.

    Kimodo's neutral_joints are the rest pose's joint PLACES with the root at the origin (skeleton/base.py:71-72, 112),
    and its FK turns identity local rotations into exactly that pose (skeleton/kinematics.py:47-72), so a joint's
    rest offset is its place less its parent's place."""
    names = list(skeleton.bone_order_names)
    parents = [int(p) for p in skeleton.joint_parents.tolist()]
    places = skeleton.neutral_joints.detach().cpu().double().numpy()
    joints = []
    for j, name in enumerate(names):
        p = parents[j]
        if p < 0:
            offset = np.array([0.0, -float(places[:, 1].min()), 0.0])
        else:
            offset = places[j] - places[p]
        joints.append((name, p, tuple(float(x) for x in offset)))
    return joints


def skeleton_roles(names):
    """The contract's roles from the SOMA body's own joint names; refuses if one is missing."""
    want = {"root": "Hips", "left_foot": "LeftFoot", "left_toe": "LeftToeBase", "right_foot": "RightFoot",
            "right_toe": "RightToeBase", "left_hand": "LeftHand", "right_hand": "RightHand", "head": "Head"}
    spine = [n for n in ("Spine1", "Spine2", "Chest") if n in names]
    missing = [v for v in want.values() if v not in names]
    if missing or not spine:
        raise RuntimeError("Kimodo's output body lacks the joints %s" % ", ".join(missing or ["Spine1"]))
    roles = dict(want)
    roles["spine"] = spine
    return roles


def take_from_output(out, skeleton_joints_list):
    """(root_places [T,3], local_turns [T,J,4], joint_places [T,J,3], contacts [T,4] int) from one Kimodo sample."""
    count = len(skeleton_joints_list)
    rots = np.asarray(out["local_rot_mats"], dtype=np.float64)
    places = np.asarray(out["posed_joints"], dtype=np.float64)
    roots = np.asarray(out["root_positions"], dtype=np.float64)
    contacts = np.asarray(out["foot_contacts"])
    if rots.ndim == 5:
        rots, places, roots, contacts = rots[0], places[0], roots[0], contacts[0]
    frames = rots.shape[0]
    if rots.shape != (frames, count, 3, 3) or places.shape != (frames, count, 3) or roots.shape != (frames, 3):
        raise RuntimeError("Kimodo gave an output of an unexpected shape (rotations %s, places %s, root %s)"
                           % (list(rots.shape), list(places.shape), list(roots.shape)))
    if contacts.shape == (frames, 6):
        contacts = contacts[:, CONTACT_COLUMNS]
    elif contacts.shape != (frames, 4):
        raise RuntimeError("Kimodo gave foot contacts of shape %s; expected [%d, 6] or [%d, 4]"
                           % (list(contacts.shape), frames, frames))
    turns = matrix_quaternions(rots)
    return roots, turns, places, (contacts > 0.5).astype(np.int64)


# ---- contract 2: keys, ends, path (4.5) -----------------------------------------------------------------------------
def _finite_numbers(value, count):
    if not isinstance(value, (list, tuple)) or len(value) != count:
        return None
    if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in value):
        return None
    out = np.array(value, dtype=np.float64)
    return out if np.all(np.isfinite(out)) else None


def _frame_of(item, label, frames):
    frame = item.get("frame")
    if not isinstance(frame, int) or isinstance(frame, bool):
        raise Refusal("%s needs a 'frame', a whole number" % label)
    if not 0 <= frame < frames:
        if label.startswith("path"):                       # 4.5's sentences, word for word
            raise Refusal("%s is at frame %d, outside the clip" % (label, frame))
        raise Refusal("%s is at frame %d, outside the clip (frames 0 to %d)" % (label, frame, frames - 1))
    return frame


def _possessive(label):
    return label + "'s"


def _pose(item, label, names, body):
    """(root [3], quaternions [J, 4] in body order, w >= 0) of a pose in a request, or Refusal by name."""
    root = _finite_numbers(item.get("root"), 3)
    if root is None:
        raise Refusal("%s needs a 'root', the root joint's place [x, y, z] in metres" % label)
    turns = item.get("turns")
    if not isinstance(turns, dict):
        raise Refusal("%s needs 'turns', every joint's turn by name" % label)
    index = dict((n, i) for i, n in enumerate(names))
    for name in turns:
        if name not in index:
            raise Refusal("%s names '%s', which is not a joint of %s" % (label, name, body))
    quats = np.zeros((len(names), 4))
    for i, name in enumerate(names):
        if name not in turns:
            raise Refusal("%s has no turn for '%s'" % (label, name))
        q = _finite_numbers(turns[name], 4)
        if q is None or abs(np.linalg.norm(q) - 1.0) > UNIT_TOLERANCE:
            raise Refusal("%s turn for '%s' is not a unit quaternion" % (_possessive(label), name))
        q = q / np.linalg.norm(q)
        quats[i] = -q if q[3] < 0 else q
    return root, quats


def parse_contract2(request, frames, names, body):
    """The plan of a request's keys, ends and path. The base (Common's check_contract2, from status) refuses a bad
    request before generate runs; these checks are the second line and give the same sentences of 4.5."""
    plan = {"keys": [], "ends": [], "path": []}
    taken = {}
    keys = request.get("keys", [])
    if not isinstance(keys, list):
        raise Refusal("'keys' must be a list of key poses")
    for k, item in enumerate(keys):
        label = "key %d" % k
        if not isinstance(item, dict):
            raise Refusal("%s must be an object with frame, root and turns" % label)
        for field in item:
            if field not in ("frame", "root", "turns", "joints"):
                raise Refusal("%s has '%s', which a key does not take" % (label, field))
        frame = _frame_of(item, label, frames)
        if frame in taken:
            raise Refusal("two keys are at frame %d" % frame)
        taken[frame] = k
        parts = None
        if "joints" in item:
            parts = item["joints"]
            if not isinstance(parts, list) or not parts or not all(isinstance(p, str) for p in parts):
                raise Refusal("%s 'joints' must be a list of part names (%s)"
                              % (_possessive(label), ", ".join(PART_JOINTS)))
            for p in parts:
                if p not in PART_JOINTS:
                    raise Refusal("%s part '%s' is not one this generator takes (%s)"
                                  % (_possessive(label), p, ", ".join(PART_JOINTS)))
            if len(set(parts)) != len(parts):
                raise Refusal("%s names a part twice" % label)
        root, quats = _pose(item, label, names, body)
        plan["keys"].append({"index": k, "frame": frame, "parts": parts, "root": root, "quats": quats})

    ends = request.get("ends", {})
    if not isinstance(ends, dict):
        raise Refusal("'ends' must be an object with 'start' and/or 'end'")
    holds = 0
    for side in ends:
        if side not in ("start", "end"):
            raise Refusal("'ends' has '%s'; it takes 'start' and 'end'" % side)
    for side in ("start", "end"):
        if side not in ends:
            continue
        item = ends[side]
        label = "the held %s" % side
        if not isinstance(item, dict):
            raise Refusal("%s must be an object with hold, root and turns" % label)
        for field in item:
            if field not in ("hold", "root", "turns"):
                raise Refusal("%s has '%s', which a held end does not take" % (label, field))
        hold = item.get("hold", 1)
        if not isinstance(hold, int) or isinstance(hold, bool) or hold < 1:
            raise Refusal("%s 'hold' must be a whole number of frames, at least 1" % _possessive(label))
        holds += hold
        if holds > frames:
            raise Refusal("the held ends cover more than the clip")
        span = list(range(0, hold)) if side == "start" else list(range(frames - hold, frames))
        for f in span:
            if f in taken:
                raise Refusal("%s (frames %d to %d) and key %d (frame %d) overlap"
                              % (label, span[0], span[-1], taken[f], f))
        root, quats = _pose(item, label, names, body)
        plan["ends"].append({"index": side, "frames": span, "root": root, "quats": quats})

    whole = sum(1 for k in plan["keys"] if k["parts"] is None) + holds
    part = sum(1 for k in plan["keys"] if k["parts"] is not None) + holds
    if whole > MAX_KEYS:
        raise Refusal("keys has %d whole-body keyed frames (with the held ends); this generator takes at most %d"
                      % (whole, MAX_KEYS))
    if part > MAX_PART_KEYS:
        raise Refusal("keys has %d part-keyed frames (with the held ends); this generator takes at most %d"
                      % (part, MAX_PART_KEYS))

    path = request.get("path", [])
    if not isinstance(path, list):
        raise Refusal("'path' must be a list of ground points")
    seen = set()
    for p, item in enumerate(path):
        label = "path point %d" % p
        if not isinstance(item, dict):
            raise Refusal("%s must be an object with frame and at" % label)
        for field in item:
            if field not in ("frame", "at", "facing"):
                raise Refusal("%s has '%s', which a path point does not take" % (label, field))
        frame = _frame_of(item, label, frames)
        if frame in seen:
            raise Refusal("two path points are at frame %d" % frame)
        seen.add(frame)
        at = _finite_numbers(item.get("at"), 2)
        if at is None:
            raise Refusal("%s needs 'at', the root's ground point [x, z] in metres" % label)
        facing = None
        if "facing" in item:
            facing = _finite_numbers(item["facing"], 2)
            if facing is None or np.linalg.norm(facing) < 1e-6:
                raise Refusal("%s 'facing' must be a ground direction [x, z] with a length" % _possessive(label))
            facing = facing / np.linalg.norm(facing)
        plan["path"].append({"index": p, "frame": frame, "at": at, "facing": facing})
    return plan


def quaternion_axis_angles(q):
    """[..., 4] unit quaternions (x, y, z, w) to [..., 3] axis-angle vectors (radians), Kimodo's JSON form."""
    q = np.asarray(q, dtype=np.float64)
    q = np.where(q[..., 3:4] < 0, -q, q)
    v, w = q[..., :3], q[..., 3]
    s = np.linalg.norm(v, axis=-1)
    angle = 2.0 * np.arctan2(s, w)
    scale = np.where(s > 1e-12, angle / np.maximum(s, 1e-12), 2.0)
    return v * scale[..., None]


def facing_heading(facing):
    """A ground direction [x, z] to Kimodo's heading [cos t, sin t]. Kimodo's heading is t = atan2(d.z, -d.x) of the
    right-hip-minus-left-hip vector d (motion_rep/feature_utils.py:121-125): t = 0 faces +Z, and a body facing
    (sin t, cos t) on the ground has heading t."""
    t = np.arctan2(facing[0], facing[1])
    return [float(np.cos(t)), float(np.sin(t))]


def kimodo_constraints(plan, frames):
    """Kimodo's own constraint dicts (its JSON form, docs/source/user_guide/constraints.md) for a checked plan."""
    out = []
    whole = [(k["frame"], k["root"], k["quats"]) for k in plan["keys"] if k["parts"] is None]
    for end in plan["ends"]:
        whole += [(f, end["root"], end["quats"]) for f in end["frames"]]
    if whole:
        whole.sort(key=lambda w: w[0])
        out.append({"type": "fullbody", "frame_indices": [w[0] for w in whole],
                    "root_positions": [w[1].tolist() for w in whole],
                    "local_joints_rot": [quaternion_axis_angles(w[2]).tolist() for w in whole]})
    for k in plan["keys"]:
        if k["parts"] is not None:
            out.append({"type": "end-effector", "joint_names": list(k["parts"]), "frame_indices": [k["frame"]],
                        "root_positions": [k["root"].tolist()],
                        "local_joints_rot": [quaternion_axis_angles(k["quats"]).tolist()]})
    held = []
    for end in plan["ends"]:
        held += [(f, end["root"], end["quats"]) for f in end["frames"]]
    if held:
        held.sort(key=lambda w: w[0])
        out.append({"type": "end-effector", "joint_names": list(HOLD_PARTS), "frame_indices": [w[0] for w in held],
                    "root_positions": [w[1].tolist() for w in held],
                    "local_joints_rot": [quaternion_axis_angles(w[2]).tolist() for w in held]})
    for with_facing in (False, True):
        points = [p for p in plan["path"] if (p["facing"] is not None) == with_facing]
        if points:
            entry = {"type": "root2d", "frame_indices": [p["frame"] for p in points],
                     "smooth_root_2d": [p["at"].tolist() for p in points]}
            if with_facing:
                entry["global_root_heading"] = [facing_heading(p["facing"]) for p in points]
            out.append(entry)
    return out


class BodyFK(object):
    """Forward kinematics of the written body: world turns and places of every joint, from local quaternions."""

    def __init__(self, joints):
        self.names = [j[0] for j in joints]
        self.parents = [j[1] for j in joints]
        self.offsets = np.array([j[2] for j in joints], dtype=np.float64)
        depth = []
        for i in range(len(joints)):
            d, p = 0, self.parents[i]
            while p >= 0:
                d, p = d + 1, self.parents[p]
            depth.append(d)
        self.order = sorted(range(len(joints)), key=lambda i: depth[i])

    def run(self, roots, quats, as_written=True):
        """roots [T, 3], quats [T, J, 4] -> (world turns [T, J, 3, 3], places [T, J, 3]). as_written: through float32,
        as the .glb holds the values."""
        roots = np.asarray(roots, dtype=np.float64)
        quats = np.asarray(quats, dtype=np.float64)
        offsets = self.offsets
        if as_written:
            roots = roots.astype(np.float32).astype(np.float64)
            quats = quats.astype(np.float32).astype(np.float64)
            offsets = offsets.astype(np.float32).astype(np.float64)
        quats = quats / np.linalg.norm(quats, axis=-1, keepdims=True)
        local = quaternion_matrices(quats)
        rot = np.zeros(local.shape)
        pos = np.zeros(quats.shape[:-1] + (3,))
        for j in self.order:
            p = self.parents[j]
            if p < 0:
                rot[:, j] = local[:, j]
                pos[:, j] = roots
            else:
                rot[:, j] = rot[:, p] @ local[:, j]
                pos[:, j] = pos[:, p] + rot[:, p] @ offsets[j]
        return rot, pos


def _angle_deg(ra, rb):
    cos = (np.trace(np.swapaxes(ra, -1, -2) @ rb, axis1=-2, axis2=-1) - 1.0) / 2.0
    return np.degrees(np.arccos(np.clip(cos, -1.0, 1.0)))


def _facing_of(places, at):
    """The ground direction [x, z] the body faces, by Kimodo's own hip rule (feature_utils.py:121-125)."""
    d = places[at["RightLeg"]] - places[at["LeftLeg"]]
    t = np.arctan2(d[2], -d[0])
    return np.array([np.sin(t), np.cos(t)])


def _r1(x):
    return round(float(x), 1)


def measure_missed(plan, fk, take_rot, take_pos, part_names):
    """The `missed` list of 4.5: the take as written against each requested pose, at its frame.
    part_names(parts) -> (position joint names, turn joint names) the generator targets for a part key."""
    at = dict((n, i) for i, n in enumerate(fk.names))
    missed = []

    def compare(frame, root, quats, pos_names, rot_names):
        rot_t, pos_t = fk.run(root[None], quats[None])
        rows, cms = [], []
        for name in pos_names:
            j = at[name]
            cm = float(np.linalg.norm(take_pos[frame, j] - pos_t[0, j])) * 100.0
            row = {"joint": name, "cm": _r1(cm)}
            if rot_names is None or name in rot_names:
                row["deg"] = _r1(_angle_deg(take_rot[frame, j], rot_t[0, j]))
            rows.append(row)
            cms.append(cm)
        worst = int(np.argmax(cms))
        return rows, float(np.mean(cms)), cms[worst], pos_names[worst]

    for k in plan["keys"]:
        if k["parts"] is None:
            rows, mean, worst, worst_joint = compare(k["frame"], k["root"], k["quats"], fk.names, None)
            joints = "all"
        else:
            pos_names, rot_names = part_names(k["parts"])
            rows, mean, worst, worst_joint = compare(k["frame"], k["root"], k["quats"], pos_names, rot_names)
            joints = list(k["parts"])
        missed.append({"part": "keys", "index": k["index"], "frame": k["frame"], "joints": joints,
                       "mean_cm": _r1(mean), "max_cm": _r1(worst), "max_joint": worst_joint, "per_joint": rows})
    for end in plan["ends"]:
        best = None
        for f in end["frames"]:
            _, mean, worst, worst_joint = compare(f, end["root"], end["quats"], fk.names, None)
            if best is None or mean > best[1]:
                best = (f, mean, worst, worst_joint)
        missed.append({"part": "ends", "index": end["index"], "frame": best[0], "joints": "all",
                       "mean_cm": _r1(best[1]), "max_cm": _r1(best[2]), "max_joint": best[3], "per_joint": []})
    root = at[fk.names[fk.parents.index(-1)]]
    for p in plan["path"]:
        ground = take_pos[p["frame"], root][[0, 2]]
        entry = {"part": "path", "index": p["index"], "frame": p["frame"],
                 "cm": _r1(np.linalg.norm(ground - p["at"]) * 100.0), "deg": None}
        if p["facing"] is not None:
            got = _facing_of(take_pos[p["frame"]], at)
            entry["deg"] = _r1(np.degrees(np.arccos(np.clip(float(np.dot(got, p["facing"])), -1.0, 1.0))))
        missed.append(entry)
    return missed


class KimodoGenerator(GeneratorServer):
    """GraphCode motion generator: Kimodo (NVIDIA), text to motion (protocol 1)."""

    adapter_version = ADAPTER_VERSION
    # The base (contract 4.2 [r3]) takes "" and refuses a worded prompt with this while status says "text": false.
    no_text_sentence = NO_TEXT_SENTENCE

    @classmethod
    def add_arguments(cls, parser):
        parser.add_argument("--model", default=DEFAULT_MODEL, help="Kimodo checkpoint (default %s)" % DEFAULT_MODEL)
        parser.add_argument("--steps", type=int, default=100, help="denoising steps per motion (default 100)")
        parser.add_argument("--post-processing", choices=["on", "off"], default="on",
                            help="Kimodo's foot-skate and constraint clean-up (default on)")
        parser.add_argument("--device", default="auto", help="auto (cuda when present), cuda, cuda:N or cpu")

    def __init__(self, args):
        GeneratorServer.__init__(self, args)
        self.state = "loading"
        self.model = None
        self.model_name = args.model
        self.device = None
        self.text = False
        self.text_encoder_device = "none"
        self.text_note = "not loaded yet"
        self.post_processing = args.post_processing == "on"
        self.post_processing_note = "not loaded yet"
        self.body = None
        self.joints = None
        self.fk = None
        self._load_constraints = None
        self.roles = None
        self.version = "unknown"
        self.load_seconds = None
        self.text_load_seconds = None
        self.warmup_seconds = None
        self._torch = None
        self._seed_everything = None

    # ---- loading -----------------------------------------------------------------------------------------------
    def load(self):
        started = time.monotonic()
        try:
            os.environ.setdefault("HF_HUB_OFFLINE", "1")        # never download from inside the server
            os.environ.setdefault("TQDM_DISABLE", "1")          # Kimodo's multi-prompt path always prints tqdm bars
            os.environ.setdefault("TEXT_ENCODER_MODE", "local")
            self.version = _installed_commit()
            import torch
            from kimodo import load_model
            from kimodo.tools import seed_everything
            self._torch = torch
            self._seed_everything = seed_everything
            device = self.args.device
            if device == "auto":
                device = "cuda" if torch.cuda.is_available() else "cpu"
            self._check_post_processing()
            encoder = self._make_text_encoder()
            if encoder is None:
                encoder = _NoTextEncoder(torch)
            model, resolved = load_model(self.args.model, device=device, text_encoder=encoder,
                                         return_resolved_name=True)
            try:
                from kimodo.model.registry import get_model_info
                info = get_model_info(resolved)
                self.model_name = info.display_name if info is not None else resolved
            except Exception:
                self.model_name = resolved
            if int(round(float(model.fps))) != FPS:
                raise RuntimeError("the model runs at %s fps; this adapter writes %d" % (model.fps, FPS))
            skeleton = model.output_skeleton
            self.joints = skeleton_joints(skeleton)
            self.roles = skeleton_roles([j[0] for j in self.joints])
            self.fk = BodyFK(self.joints)
            from kimodo.constraints import load_constraints_lst
            self._load_constraints = load_constraints_lst
            names = set(self.fk.names)
            for part in PART_JOINTS:                 # every target the model's own body names is on the output body
                missing = [n for n in sum(model.skeleton.expand_joint_names([part]), []) if n not in names]
                if missing:
                    raise RuntimeError("Kimodo's part '%s' targets joints %s that the output body lacks"
                                       % (part, ", ".join(missing)))
            self.body = skeleton.name
            self.model = model
            self.device = str(device)
            self.load_seconds = round(time.monotonic() - started, 2)
            sys.stderr.write("Kimodo loaded: %s on %s in %.1f s (text encoder: %s)\n"
                             % (self.model_name, self.device, self.load_seconds, self.text_note))
            warm = time.monotonic()
            with self._run_lock:                                   # nobody can generate during the warm-up
                self._call(prompt="", frames=31, seed=0, steps=min(10, self.args.steps))
                if self.device.startswith("cuda"):
                    torch.cuda.synchronize()
            self.warmup_seconds = round(time.monotonic() - warm, 2)
            sys.stderr.write("Kimodo warm in %.1f s; ready\n" % self.warmup_seconds)
            sys.stderr.flush()
            self.state = "ready"
        except Exception as exc:
            traceback.print_exc()
            self.error = "Kimodo could not be loaded: %s" % (str(exc).strip() or exc.__class__.__name__)
            self.state = "failed"

    def _check_post_processing(self):
        """Post-processing needs Kimodo's compiled motion_correction module (imported lazily at
        kimodo/postprocess.py:313). An install made without a C++ compiler lacks it: run with post-processing off."""
        if self.args.post_processing == "off":
            self.post_processing = False
            self.post_processing_note = "off: started with --post-processing off"
            return
        try:
            from motion_correction import motion_postprocess  # noqa: F401  (the very import Kimodo makes)
            self.post_processing = True
            self.post_processing_note = "on"
        except Exception as exc:
            self.post_processing = False
            self.post_processing_note = ("off: Kimodo's motion_correction module is not installed (it is compiled "
                                         "at setup and needs a C++ compiler): %s"
                                         % (str(exc).strip()[:200] or exc.__class__.__name__))
            sys.stderr.write("Kimodo post-processing %s\n" % self.post_processing_note)

    def _make_text_encoder(self):
        """Kimodo's own in-process text encoder when its files are installed, else None (and say why)."""
        present, why = _encoder_files_present()
        if not present:
            self.text, self.text_encoder_device, self.text_note = False, "none", why
            return None
        started, here = time.monotonic(), os.getcwd()
        try:
            from kimodo.model.load_model import _build_local_text_encoder_conf
            from kimodo.model.loading import instantiate_from_dict
            local_dir = os.environ.get("TEXT_ENCODERS_DIR")
            try:
                if local_dir:
                    # The mntp adapter's adapter_config.json names its base by the repo id
                    # "meta-llama/Meta-Llama-3-8B-Instruct", and transformers opens that as a folder relative to
                    # the working folder (offline, nothing else resolves it): build the encoder from inside
                    # TEXT_ENCODERS_DIR, where that relative folder is the installed base.
                    os.chdir(local_dir)
                encoder = instantiate_from_dict(_build_local_text_encoder_conf())
            finally:
                os.chdir(here)
            self.text_load_seconds = round(time.monotonic() - started, 2)
            self.text = True
            self.text_encoder_device = str(getattr(encoder, "_device", None) or "unknown")
            self.text_note = "loaded on %s" % self.text_encoder_device
            return encoder
        except Exception as exc:
            traceback.print_exc()
            self.text, self.text_encoder_device = False, "none"
            self.text_note = "its files are present but it did not load (%s)" % (str(exc).strip()[:200] or
                                                                                exc.__class__.__name__)
            return None

    # ---- the protocol ------------------------------------------------------------------------------------------
    def status(self):
        return {"generator": GENERATOR, "generator_version": self.version, "adapter_version": self.adapter_version,
                "model": self.model_name, "device": self.device or "none",
                "text_encoder_device": self.text_encoder_device, "body": self.body or "somaskel77", "fps": FPS,
                "max_frames": MAX_FRAMES, "forward": FORWARD, "repeatable": True,
                "takes": list(TAKES),
                # contract 2 (4.5):
                "max_keys": MAX_KEYS, "max_part_keys": MAX_PART_KEYS, "part_joints": list(PART_JOINTS),
                "joints": [j[0] for j in self.joints] if self.joints else [],
                # extra fields (the engine ignores them):
                "text": self.text, "text_note": self.text_note, "steps": self.args.steps,
                "post_processing": self.post_processing, "post_processing_note": self.post_processing_note,
                "load_seconds": self.load_seconds, "text_load_seconds": self.text_load_seconds,
                "warmup_seconds": self.warmup_seconds}

    def _part_names(self, parts):
        """(place joint names, turn joint names) Kimodo targets for a part key (skeleton/base.py:135-173)."""
        rot_names, pos_names = self.model.skeleton.expand_joint_names(list(parts))
        return pos_names, set(rot_names)

    def _call(self, prompt, frames, seed, steps=None, constraints=None):
        """Contract 1: Kimodo's multi-prompt route. Contract 2 (constraints given): the single-prompt route the lead
        ruled for every keyed request: an end-effector set fails under multi_prompt=True (its indices are rebuilt on
        the CPU, constraints.py:351-352), so multi_prompt=False, list arguments, num_samples=1, sets on the device."""
        self._seed_everything(seed)
        if constraints is None:
            return self.model([prompt], [frames], num_denoising_steps=steps or self.args.steps, num_samples=1,
                              multi_prompt=True, post_processing=self.post_processing,
                              return_numpy=True, progress_bar=lambda x: x)
        constraint_lst = self._load_constraints(constraints, self.model.skeleton, device=self.model.device)
        return self.model([prompt], [frames], num_denoising_steps=steps or self.args.steps, num_samples=1,
                          multi_prompt=False, constraint_lst=constraint_lst, post_processing=self.post_processing,
                          return_numpy=True, progress_bar=lambda x: x)

    def generate(self, request, folder):
        frames = request["frames"]
        seed = request.get("seed", DEFAULT_SEED)
        prompt = request["prompt"]
        plan, constraints = None, None
        if any(part in request for part in CONTRACT2_PARTS):
            plan = parse_contract2(request, frames, self.fk.names, self.body)
            constraints = kimodo_constraints(plan, frames)
        written = []
        for i in range(request.get("samples", DEFAULT_SAMPLES)):
            started = time.monotonic()
            try:
                out = self._call(prompt, frames, seed + i, constraints=constraints)
            except Exception as exc:
                if self._torch is not None and isinstance(exc, getattr(self._torch.cuda, "OutOfMemoryError", ())):
                    self._torch.cuda.empty_cache()
                    raise RuntimeError("out of GPU memory making sample %d" % i)
                raise
            roots, turns, places, contacts = take_from_output(out, self.joints)
            if turns.shape[0] != frames:
                raise RuntimeError("Kimodo made %d frames where %d were asked" % (turns.shape[0], frames))
            meta = self.take_meta(request, i)
            meta["roles"] = self.roles
            meta["contacts"] = {"parts": CONTACT_PARTS, "frames": contacts.tolist()}
            meta["missed"] = []
            if plan is not None:
                take_rot, take_pos = self.fk.run(roots, turns)
                meta["missed"] = measure_missed(plan, self.fk, take_rot, take_pos, self._part_names)
            glb, js = write_take(os.path.join(folder, "take_%02d" % i), self.joints, roots, turns, FPS, meta,
                                 joint_places=places)
            written.append({"glb": glb, "json": js})
            sys.stderr.write("Kimodo sample %d: %d frames in %.2f s\n" % (i, frames, time.monotonic() - started))
            sys.stderr.flush()
        return written


def main(argv=None):
    return run(KimodoGenerator, argv)


if __name__ == "__main__":
    sys.exit(main())
