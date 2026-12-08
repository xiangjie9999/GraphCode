"""GraphCode motion generator, video route: an SMPL-H motion file (FlowHMR's .npz) to the take's arrays. numpy only.

The model's file (flowhmr/pipeline/v2m_inference.py save_fbx, read at commit 269e76c):
  poses   [T, 52, 3] (or [T, 156]) axis-angle, each joint's turn relative to its parent in the SMPL-H zero pose;
          joint 0 is the body's turn in the world
  trans   [T, 3] metres; the pelvis's world place is trans + J0(betas) (smplh2fbx.py adds the rest pelvis)
  betas   [1, 16] the performer's shape
  mocap_framerate  30;  foot_contacts [T, 4] optional, columns [L_Ankle, L_Foot, R_Ankle, R_Foot]
  local_joints_positions, smooth_root_pos, pelvis_world: written before the model's 180-degree turn and floor shift,
          by a separate head: never read here.
Space: +Y up, metres, right-handed; the floor is y = 0 (the lowest mesh vertex at frame 0, in the "origin" file).

Bone lengths are not in the motion file. They come from the user's own SMPL-H body model file (model.npz:
v_template, shapedirs, J_regressor, kintree_table), which this module reads where the user put it and never copies.

    body = load_body_model(path)
    motion = read_motion(npz_path)
    take = build_take(motion, body, first=0, count=None)
    take["joints"], take["root_places"], take["local_turns"], take["joint_places"], take["fps"], take["meta"]

The take (contract 4.3): the SMPL-H zero pose as rest (identity turns), facing +Z at frame 0 with the root's ground
point at the origin (the turn and offset taken off are in meta "source", a record only). One body for every video
(RULED 7 Dec): the neutral shape (betas 0), body "smplh52"; the root path is scaled by the neutral pelvis height over
the performer's, and the performer's betas stay in meta "source".

The floor (RULED 7 Dec, the text generator's convention): a generator body stands on the floor BY ITS JOINTS. The
engine reads its sole at the joints (GcGeneratorBody.h FSoleCalibration, CalibrateSole(.., bAtJoints=true): the
ankle and the joints under it) and lifts the character by that sole; the Kimodo adapter's skeleton_joints stands the
lowest rest joint on y = 0. So here too: the rest root offset stands the lowest rest joint on y = 0, and the motion is
lowered by that joint's height above the mesh sole (the model floors the mesh), else the feet would hover by it.

Joint names (RULED 7 Dec): the model's names, except four the engine's body map would misread: L_Foot / R_Foot are
the ball of the foot and become L_Ball / R_Ball, L_Collar / R_Collar become L_Clavicle / R_Clavicle (the map strips
the side mark and wants exactly "ball" and "clavicle"). meta "renamed_joints" records it.
"""

import math

import numpy as np

# SMPL-H's 52 joints, named as the model's own FBX writer names them (flowhmr/core/export/fbx_utils.py SMPLH_JOINT2NUM).
MODEL_JOINTS = [
    "Pelvis", "L_Hip", "R_Hip", "Spine1", "L_Knee", "R_Knee", "Spine2", "L_Ankle", "R_Ankle", "Spine3",
    "L_Foot", "R_Foot", "Neck", "L_Collar", "R_Collar", "Head", "L_Shoulder", "R_Shoulder", "L_Elbow", "R_Elbow",
    "L_Wrist", "R_Wrist",
    "L_Index1", "L_Index2", "L_Index3", "L_Middle1", "L_Middle2", "L_Middle3", "L_Pinky1", "L_Pinky2", "L_Pinky3",
    "L_Ring1", "L_Ring2", "L_Ring3", "L_Thumb1", "L_Thumb2", "L_Thumb3",
    "R_Index1", "R_Index2", "R_Index3", "R_Middle1", "R_Middle2", "R_Middle3", "R_Pinky1", "R_Pinky2", "R_Pinky3",
    "R_Ring1", "R_Ring2", "R_Ring3", "R_Thumb1", "R_Thumb2", "R_Thumb3",
]
# The joint tree is the user's own: read from their body model's kintree_table row 0 (load_body_model), never kept here.
COUNT = 52
BODY = "smplh52"
FORWARD = "+Z"
# The take's names: the model's, four renamed so the engine's body map reads them (BoneOfKind wants "ball", "clavicle").
RENAMED = {"L_Foot": "L_Ball", "R_Foot": "R_Ball", "L_Collar": "L_Clavicle", "R_Collar": "R_Clavicle"}
JOINTS = [RENAMED.get(n, n) for n in MODEL_JOINTS]
ROLES = {"root": "Pelvis", "left_foot": "L_Ankle", "left_toe": "L_Ball", "right_foot": "R_Ankle",
         "right_toe": "R_Ball", "left_hand": "L_Wrist", "right_hand": "R_Wrist", "head": "Head",
         "spine": ["Spine1", "Spine2", "Spine3"]}
HANDS = {"left": JOINTS[22:37], "right": JOINTS[37:52]}
# foot_contacts columns (motion_rep.py: joint_ids (7, 10, 8, 11) = [L_ankle, L_toe, R_ankle, R_toe]) as the take's parts.
CONTACT_PARTS = ["left_heel", "left_toe", "right_heel", "right_toe"]
CONTACT_THRESHOLD = 0.5


class MotionError(ValueError):
    """A motion or body model file this module cannot read: the sentence says which and why."""


def _finite(a):
    return bool(np.all(np.isfinite(a)))


# ---- the user's body model ------------------------------------------------------------------------------------------
def load_body_model(path):
    """The SMPL-H body model's arrays from the user's model.npz: {v_template [V,3], shapedirs [V,3,B], J_regressor
    [52,V]}. Only looks at the file the user installed; nothing of it is copied or written anywhere."""
    try:
        with np.load(path, allow_pickle=False) as data:
            keys = set(data.files)
            missing = [k for k in ("v_template", "shapedirs", "J_regressor", "kintree_table") if k not in keys]
            if missing:
                raise MotionError("the body model %s lacks %s; it is not an SMPL-H model.npz" % (path, ", ".join(missing)))
            v_template = np.asarray(data["v_template"], dtype=np.float64)
            shapedirs = np.asarray(data["shapedirs"], dtype=np.float64)
            regressor = np.asarray(data["J_regressor"], dtype=np.float64)
            kintree = np.asarray(data["kintree_table"])
    except MotionError:
        raise
    except (OSError, ValueError) as exc:
        raise MotionError("the body model %s cannot be read (%s)" % (path, str(exc).strip() or exc.__class__.__name__))
    if v_template.ndim != 2 or v_template.shape[1] != 3:
        raise MotionError("the body model's v_template is %s, not [vertices, 3]" % list(v_template.shape))
    verts = v_template.shape[0]
    if shapedirs.ndim != 3 or shapedirs.shape[:2] != (verts, 3):
        raise MotionError("the body model's shapedirs is %s, not [%d, 3, betas]" % (list(shapedirs.shape), verts))
    if regressor.shape != (COUNT, verts):
        raise MotionError("the body model's J_regressor is %s, not [52, %d]: it is not SMPL-H's 52 joints"
                          % (list(regressor.shape), verts))
    if kintree.ndim != 2 or kintree.shape[1] != COUNT:
        raise MotionError("the body model's kintree_table is %s, not [2, 52]" % list(kintree.shape))
    # Row 0 is each joint's parent; the root's entry is the file's own "none" (-1, or its unsigned 4294967295), read as -1.
    parents = [-1] + [int(p) for p in kintree[0][1:]]
    bad = [j for j in range(1, COUNT) if not 0 <= parents[j] < j]
    if bad:
        raise MotionError("the body model's kintree_table gives joint %d the parent %d: each joint's parent must come "
                          "before it, as in SMPL-H's order" % (bad[0], parents[bad[0]]))
    if not (_finite(v_template) and _finite(shapedirs) and _finite(regressor)):
        raise MotionError("the body model holds numbers that are not finite")
    return {"v_template": v_template, "shapedirs": shapedirs, "J_regressor": regressor, "parents": parents,
            "path": path}


def rest_body(body, betas):
    """(joint places [52,3], sole height) of the body shaped by `betas`: J_regressor @ (v_template + shapedirs . betas),
    as the model's FBX writer computes them (smplh2fbx.get_offsets_from_beta); the sole is the lowest vertex's y."""
    betas = np.asarray(betas, dtype=np.float64).reshape(-1)
    count = min(betas.shape[0], body["shapedirs"].shape[2])
    shaped = body["v_template"] + body["shapedirs"][:, :, :count] @ betas[:count]
    return body["J_regressor"] @ shaped, float(shaped[:, 1].min())


# ---- the model's motion file ---------------------------------------------------------------------------------------
def read_motion(path):
    """The motion file's arrays: {poses [T,52,3], trans [T,3], betas [B], fps, contacts [T,4] or None, frames}."""
    try:
        with np.load(path, allow_pickle=False) as data:
            files = set(data.files)
            for key in ("poses", "trans", "betas"):
                if key not in files:
                    raise MotionError("%s has no '%s': it is not an SMPL-H motion file" % (path, key))
            poses = np.asarray(data["poses"], dtype=np.float64)
            trans = np.asarray(data["trans"], dtype=np.float64)
            betas = np.asarray(data["betas"], dtype=np.float64)
            fps = float(data["mocap_framerate"]) if "mocap_framerate" in files else 30.0
            contacts = np.asarray(data["foot_contacts"], dtype=np.float64) if "foot_contacts" in files else None
    except MotionError:
        raise
    except (OSError, ValueError, TypeError) as exc:
        raise MotionError("%s cannot be read as a motion file (%s)" % (path, str(exc).strip() or exc.__class__.__name__))
    if poses.ndim == 2 and poses.shape[1] == COUNT * 3:
        poses = poses.reshape(poses.shape[0], COUNT, 3)
    if poses.ndim != 3 or poses.shape[1:] != (COUNT, 3):
        raise MotionError("%s: poses is %s, not [frames, 52, 3] (SMPL-H)" % (path, list(poses.shape)))
    frames = poses.shape[0]
    if frames < 2:
        raise MotionError("%s holds %d frame; a take needs at least 2" % (path, frames))
    if trans.shape != (frames, 3):
        raise MotionError("%s: trans is %s, not [%d, 3]" % (path, list(trans.shape), frames))
    if betas.ndim == 2:
        betas = betas[0]
    if betas.ndim != 1 or betas.shape[0] < 1:
        raise MotionError("%s: betas is %s, not [1, betas]" % (path, list(betas.shape)))
    if not (_finite(poses) and _finite(trans) and _finite(betas)):
        raise MotionError("%s holds numbers that are not finite" % path)
    if not (math.isfinite(fps) and fps > 0):
        raise MotionError("%s: mocap_framerate %r is not a rate" % (path, fps))
    if contacts is not None and contacts.shape != (frames, 4):
        raise MotionError("%s: foot_contacts is %s, not [%d, 4]" % (path, list(contacts.shape), frames))
    return {"poses": poses, "trans": trans, "betas": betas, "fps": fps, "contacts": contacts, "frames": frames,
            "path": path}


# ---- turns ---------------------------------------------------------------------------------------------------------
def axis_angle_matrices(aa):
    """[..., 3] axis-angle to [..., 3, 3] rotation matrices (Rodrigues)."""
    aa = np.asarray(aa, dtype=np.float64)
    angle = np.linalg.norm(aa, axis=-1, keepdims=True)
    safe = np.where(angle < 1e-12, 1.0, angle)
    k = aa / safe
    x, y, z = k[..., 0], k[..., 1], k[..., 2]
    zero = np.zeros_like(x)
    kmat = np.stack([np.stack([zero, -z, y], -1), np.stack([z, zero, -x], -1), np.stack([-y, x, zero], -1)], -2)
    s = np.sin(angle)[..., None]
    c = np.cos(angle)[..., None]
    eye = np.broadcast_to(np.eye(3), kmat.shape)
    m = eye + s * kmat + (1.0 - c) * (kmat @ kmat)
    small = (angle[..., 0] < 1e-12)
    m[small] = np.eye(3)
    return m


def axis_angle_quaternions(aa):
    """[..., 3] axis-angle to [..., 4] unit quaternions (x, y, z, w)."""
    aa = np.asarray(aa, dtype=np.float64)
    angle = np.linalg.norm(aa, axis=-1, keepdims=True)
    half = 0.5 * angle
    scale = np.where(angle < 1e-12, 0.5, np.sin(half) / np.where(angle < 1e-12, 1.0, angle))
    return np.concatenate([aa * scale, np.cos(half)], axis=-1)


def quaternion_multiply(a, b):
    """a * b for [..., 4] quaternions (x, y, z, w): the turn b, then a."""
    ax, ay, az, aw = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    bx, by, bz, bw = b[..., 0], b[..., 1], b[..., 2], b[..., 3]
    return np.stack([aw * bx + ax * bw + ay * bz - az * by,
                     aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw,
                     aw * bw - ax * bx - ay * by - az * bz], axis=-1)


def yaw_matrix(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])


def forward_kinematics(parents, offsets, root_places, local_mats):
    """[T, 52, 3] world places: root at root_places; a child at its parent's place plus the parent's world turn of its
    rest offset (parents come before their children: load_body_model checks it)."""
    frames = local_mats.shape[0]
    world_rot = np.zeros((frames, COUNT, 3, 3))
    world_pos = np.zeros((frames, COUNT, 3))
    for j in range(COUNT):
        p = parents[j]
        if p < 0:
            world_rot[:, j] = local_mats[:, j]
            world_pos[:, j] = root_places
        else:
            world_rot[:, j] = world_rot[:, p] @ local_mats[:, j]
            world_pos[:, j] = world_pos[:, p] + world_rot[:, p] @ offsets[j]
    return world_pos


def heading(places):
    """The ground heading (radians about +Y, 0 = facing +Z) of each frame's hips, as the model defines it
    (motion_rep._compute_heading_angle): atan2(r_hip_z - l_hip_z, -(r_hip_x - l_hip_x))."""
    left, right = places[..., 1, :], places[..., 2, :]
    return np.arctan2(right[..., 2] - left[..., 2], -(right[..., 0] - left[..., 0]))


# ---- the take ------------------------------------------------------------------------------------------------------
def _round(x, digits=4):
    return float(round(float(x), digits))


def build_take(motion, body, first=0, count=None):
    """The take's arrays and meta parts for frames first .. first+count-1 of the motion (all when count is None).

    Returns {"joints": [(name, parent, offset)], "root_places" [T,3], "local_turns" [T,52,4], "joint_places" [T,52,3],
    "fps", "frames", "body", "meta": {roles, renamed_joints, hands, contacts?, source}}."""
    total = motion["frames"]
    if count is None:
        count = total - first
    if first < 0 or count < 2 or first + count > total:
        raise MotionError("frames %d to %d are outside the motion's %d frames (0 to %d)"
                          % (first, first + count - 1, total, total - 1))
    sl = slice(first, first + count)
    poses = motion["poses"][sl]
    trans = motion["trans"][sl]

    performer, performer_sole = rest_body(body, motion["betas"])
    pelvis = trans + performer[0]                                    # the performer's pelvis in the model's world
    rest, sole = rest_body(body, np.zeros_like(motion["betas"]))     # the one body: the neutral shape
    scale = (rest[0, 1] - sole) / (performer[0, 1] - performer_sole)
    if not (math.isfinite(scale) and 0.3 < scale < 3.0):
        raise MotionError("the performer's pelvis height gives a body scale of %r; the body model or the shape is "
                          "not a person's" % scale)
    pelvis = pelvis * scale                                          # about the floor (y = 0) and the world origin
    # The floor at the joints: the model floors the mesh sole; the engine reads a generator body's sole at its joints.
    lowest = float(rest[:, 1].min())
    lowered = lowest - sole
    pelvis[:, 1] -= lowered

    parents = body["parents"]                                          # the user's own tree (kintree_table)
    offsets = np.zeros((COUNT, 3))
    for j in range(1, COUNT):
        offsets[j] = rest[j] - rest[parents[j]]
    mats = axis_angle_matrices(poses)

    # Facing +Z at frame 0, the root's ground point at the origin (the take's space, as the text generator's).
    places0 = forward_kinematics(parents, offsets, pelvis[:1], mats[:1])
    turn = float(heading(places0)[0])
    unturn = yaw_matrix(-turn)
    ground0 = np.array([pelvis[0, 0], 0.0, pelvis[0, 2]])
    root_places = (pelvis - ground0) @ unturn.T
    mats = mats.copy()
    mats[:, 0] = unturn @ mats[:, 0]
    quats = axis_angle_quaternions(poses)
    yaw_q = np.array([0.0, math.sin(-turn / 2.0), 0.0, math.cos(-turn / 2.0)])
    quats[:, 0] = quaternion_multiply(np.broadcast_to(yaw_q, quats[:, 0].shape), quats[:, 0])
    joint_places = forward_kinematics(parents, offsets, root_places, mats)

    joints = [(JOINTS[0], -1, (0.0, float(rest[0, 1] - lowest), 0.0))]   # the lowest rest joint on y = 0
    for j in range(1, COUNT):
        joints.append((JOINTS[j], parents[j], tuple(float(v) for v in offsets[j])))

    meta = {"roles": dict(ROLES),
            "renamed_joints": dict(RENAMED),
            "hands": {"left": list(HANDS["left"]), "right": list(HANDS["right"])},
            "source": {"frames_in_motion": [first, first + count - 1],
                       "turned_deg": _round(math.degrees(-turn), 3),
                       "moved_m": [_round(-ground0[0]), 0.0, _round(-ground0[2])],
                       "scale": _round(scale, 5),
                       "floor_lowered_m": _round(lowered, 5),
                       "betas": [_round(b, 5) for b in motion["betas"]],
                       "performer_height_m": _round(_height(body, motion["betas"]), 3)}}
    if motion["contacts"] is not None:
        rows = (motion["contacts"][sl] > CONTACT_THRESHOLD).astype(np.int64)
        meta["contacts"] = {"parts": list(CONTACT_PARTS), "frames": rows.tolist()}
    return {"joints": joints, "root_places": root_places, "local_turns": quats, "joint_places": joint_places,
            "fps": _rate(motion["fps"]),
            "frames": count, "body": BODY, "meta": meta}


def _rate(fps):
    """A whole rate as an int (the take writes it as JSON's integer), any other as it is."""
    return int(round(fps)) if abs(fps - round(fps)) < 1e-6 else float(fps)


def _height(body, betas):
    """The shaped body's height at rest: its highest vertex over its lowest (metres)."""
    betas = np.asarray(betas, dtype=np.float64).reshape(-1)
    count = min(betas.shape[0], body["shapedirs"].shape[2])
    shaped = body["v_template"] + body["shapedirs"][:, :, :count] @ betas[:count]
    return float(shaped[:, 1].max() - shaped[:, 1].min())
