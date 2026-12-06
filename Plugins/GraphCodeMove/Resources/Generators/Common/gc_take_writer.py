"""GraphCode motion generator: take writer (take contract 1).

Writes one generated motion as two files beside each other:

  <stem>.glb   binary glTF 2.0, no extension: one scene holding the generator's skeleton (one node per joint, by its
               own names, rest pose with identity turns), one skinned mesh (a box along each bone, each box skinned
               whole to its joint) and one animation (a rotation channel per joint, a translation channel on the
               root, LINEAR, times frame / fps). glTF space: metres, Y up, right handed, the body facing +Z.
  <stem>.json  the take's meta (the take contract), with "fps" and "frames" filled in by this writer.

numpy only. The same input gives the same bytes.

    write_take(path_stem, joints, root_places, local_turns, fps, meta, joint_places=None) -> (glb_path, json_path)

joints       list of (name, parent_index, rest_offset_xyz); exactly one parent_index is -1 (the root: the body's
             moving root, its pelvis or hips). The root's offset is its place in the rest pose (a T-pose).
root_places  [T, 3] metres, the root joint's place per frame (written as the root's translation).
local_turns  [T, J, 4] local joint turns per frame as quaternions (x, y, z, w), relative to the rest pose.
fps          frames per second (> 0).
meta         the take.json body (dict). "fps", "frames" and "check" are set by the writer.
joint_places optional [T, J, 3] metres, the generator's own place of every joint per frame. When given, the writer
             rebuilds every place from the values exactly as written (float32) and puts the largest miss in
             check.fk_max_error_mm; over 1 mm it writes nothing and raises ValueError. When not given, the check is
             null.
"""

import json
import os
import struct

import numpy as np

WRITER_VERSION = "0.1.0"

BONE_HALF_THICKNESS = 0.01   # a 2 cm square section along each bone
LEAF_HALF_SIZE = 0.02        # a 4 cm cube on a joint with no child
MIN_BONE_LENGTH = 0.01       # a bone shorter than 1 cm gets the cube too
MAX_FK_ERROR_MM = 1.0        # a take whose written turns miss the generator's own places by more is refused

_GLB_MAGIC = 0x46546C67
_CHUNK_JSON = 0x4E4F534A
_CHUNK_BIN = 0x004E4942

_FLOAT = 5126
_UBYTE = 5121
_USHORT = 5123
_UINT = 5125
_ARRAY_BUFFER = 34962
_ELEMENT_ARRAY_BUFFER = 34963


def _check_joints(joints):
    if not joints:
        raise ValueError("the body has no joints")
    names, parents, offsets = [], [], []
    for i, joint in enumerate(joints):
        if len(joint) != 3:
            raise ValueError("joint %d is not (name, parent_index, rest_offset_xyz)" % i)
        name, parent, offset = joint
        if not isinstance(name, str) or not name:
            raise ValueError("joint %d has no name" % i)
        parent = int(parent)
        if parent != -1 and not 0 <= parent < len(joints):
            raise ValueError("joint '%s' names parent %d, which is not a joint" % (name, parent))
        if parent == i:
            raise ValueError("joint '%s' is its own parent" % name)
        offset = np.asarray(offset, dtype=np.float64)
        if offset.shape != (3,) or not np.all(np.isfinite(offset)):
            raise ValueError("joint '%s' has no rest offset of three finite numbers" % name)
        names.append(name)
        parents.append(parent)
        offsets.append(offset)
    if len(set(names)) != len(names):
        seen, twice = set(), []
        for n in names:
            if n in seen:
                twice.append(n)
            seen.add(n)
        raise ValueError("joint names repeat: %s" % ", ".join(sorted(set(twice))))
    roots = [i for i, p in enumerate(parents) if p == -1]
    if len(roots) != 1:
        raise ValueError("the body needs exactly one root joint (parent -1); it has %d" % len(roots))
    # Rest places, walking up each chain; a cycle never reaches the root.
    places = [None] * len(joints)
    for i in range(len(joints)):
        chain, j = [], i
        while j != -1 and places[j] is None:
            if j in chain:
                raise ValueError("the joint parents form a loop at '%s'" % names[j])
            chain.append(j)
            j = parents[j]
        base = np.zeros(3) if j == -1 else places[j]
        for k in reversed(chain):
            base = base + offsets[k]
            places[k] = base
    return names, parents, np.array(offsets), np.array(places), roots[0]


def _box_faces(center, axes):
    """24 vertices (4 per face), outward normals, CCW triangles. axes: three half-extent vectors."""
    positions, normals, uvs, tris = [], [], [], []
    for k in range(3):
        ek = axes[k]
        ei, ej = axes[(k + 1) % 3], axes[(k + 2) % 3]
        unit = ek / np.linalg.norm(ek)
        for sign in (1.0, -1.0):
            n = sign * unit
            quad = [center + sign * ek - ei - ej, center + sign * ek + ei - ej,
                    center + sign * ek + ei + ej, center + sign * ek - ei + ej]
            if np.dot(np.cross(quad[1] - quad[0], quad[2] - quad[0]), n) < 0:
                quad = quad[::-1]
            base = len(positions)
            positions.extend(quad)
            normals.extend([n] * 4)
            uvs.extend([(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])
            tris.extend([base, base + 1, base + 2, base, base + 2, base + 3])
    return positions, normals, uvs, tris


def _bone_axes(start, end):
    d = end - start
    length = np.linalg.norm(d)
    unit = d / length
    helper = np.array([1.0, 0.0, 0.0]) if abs(unit[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(unit, helper)
    u /= np.linalg.norm(u)
    v = np.cross(unit, u)
    return (start + end) / 2.0, [d / 2.0, u * BONE_HALF_THICKNESS, v * BONE_HALF_THICKNESS]


def _stick_mesh(parents, places):
    count = len(parents)
    first_child = [None] * count
    for i, p in enumerate(parents):
        if p != -1 and first_child[p] is None:
            first_child[p] = i
    positions, normals, uvs, tris, owners = [], [], [], [], []
    for j in range(count):
        c = first_child[j]
        if c is not None and np.linalg.norm(places[c] - places[j]) >= MIN_BONE_LENGTH:
            center, axes = _bone_axes(places[j], places[c])
        else:
            center = places[j]
            axes = [np.array([LEAF_HALF_SIZE, 0, 0]), np.array([0, LEAF_HALF_SIZE, 0]),
                    np.array([0, 0, LEAF_HALF_SIZE])]
        p, n, uv, t = _box_faces(center, axes)
        base = len(positions)
        positions.extend(p)
        normals.extend(n)
        uvs.extend(uv)
        tris.extend(base + i for i in t)
        owners.extend([j] * len(p))
    return (np.array(positions), np.array(normals), np.array(uvs), np.array(tris), np.array(owners))


def _continuous_unit_quaternions(turns):
    q = np.array(turns, dtype=np.float64)
    norms = np.linalg.norm(q, axis=-1, keepdims=True)
    if np.any(norms < 1e-8) or not np.all(np.isfinite(q)):
        raise ValueError("local_turns holds a zero or non-finite quaternion")
    q /= norms
    for t in range(1, q.shape[0]):
        flip = np.sum(q[t] * q[t - 1], axis=-1) < 0.0
        q[t, flip] *= -1.0
    return q


class _Bin:
    def __init__(self):
        self.data = bytearray()
        self.views = []
        self.accessors = []

    def add(self, array, component, kind, target=None, minmax=False):
        array = np.ascontiguousarray(array)
        while len(self.data) % 4:
            self.data.append(0)
        raw = array.astype(array.dtype.newbyteorder("<"), copy=False).tobytes()
        view = {"buffer": 0, "byteOffset": len(self.data), "byteLength": len(raw)}
        if target is not None:
            view["target"] = target
        self.data.extend(raw)
        self.views.append(view)
        accessor = {"bufferView": len(self.views) - 1, "componentType": component,
                    "count": int(array.shape[0]), "type": kind}
        if minmax:
            flat = array.reshape(array.shape[0], -1)
            accessor["min"] = [float(x) for x in flat.min(axis=0)]
            accessor["max"] = [float(x) for x in flat.max(axis=0)]
        self.accessors.append(accessor)
        return len(self.accessors) - 1


def build_glb(joints, root_places, local_turns, fps, mesh_name="body"):
    """The .glb bytes for a take (see the module text)."""
    names, parents, offsets, places, root = _check_joints(joints)
    count = len(names)
    turns = np.asarray(local_turns, dtype=np.float64)
    if turns.ndim != 3 or turns.shape[1:] != (count, 4) or turns.shape[0] < 1:
        raise ValueError("local_turns must be [frames, %d, 4]; it is %s" % (count, list(turns.shape)))
    frames = turns.shape[0]
    roots = np.asarray(root_places, dtype=np.float64)
    if roots.shape != (frames, 3) or not np.all(np.isfinite(roots)):
        raise ValueError("root_places must be [%d, 3] finite metres; it is %s" % (frames, list(roots.shape)))
    if not (isinstance(fps, (int, float)) and fps > 0):
        raise ValueError("fps must be a number above 0")
    turns = _continuous_unit_quaternions(turns)

    positions, normals, uvs, tris, owners = _stick_mesh(parents, places)
    out = _Bin()
    a_pos = out.add(positions.astype(np.float32), _FLOAT, "VEC3", _ARRAY_BUFFER, minmax=True)
    a_nrm = out.add(normals.astype(np.float32), _FLOAT, "VEC3", _ARRAY_BUFFER)
    a_uv = out.add(uvs.astype(np.float32), _FLOAT, "VEC2", _ARRAY_BUFFER)
    joint_type, joint_component = (np.uint8, _UBYTE) if count <= 256 else (np.uint16, _USHORT)
    skin_joints = np.zeros((len(owners), 4), dtype=joint_type)
    skin_joints[:, 0] = owners
    skin_weights = np.zeros((len(owners), 4), dtype=np.float32)
    skin_weights[:, 0] = 1.0
    a_jnt = out.add(skin_joints, joint_component, "VEC4", _ARRAY_BUFFER)
    a_wgt = out.add(skin_weights, _FLOAT, "VEC4", _ARRAY_BUFFER)
    index_type, index_component = ((np.uint16, _USHORT) if len(positions) <= 65535 else (np.uint32, _UINT))
    a_idx = out.add(tris.astype(index_type), index_component, "SCALAR", _ELEMENT_ARRAY_BUFFER)

    inverse_bind = np.tile(np.eye(4, dtype=np.float64), (count, 1, 1))
    inverse_bind[:, :3, 3] = -places                     # rest turns are identity: the inverse is a translation
    column_major = np.transpose(inverse_bind, (0, 2, 1)).reshape(count, 16)
    a_ibm = out.add(column_major.astype(np.float32), _FLOAT, "MAT4")

    times = (np.arange(frames, dtype=np.float64) / float(fps)).astype(np.float32)
    a_time = out.add(times, _FLOAT, "SCALAR", minmax=True)
    samplers, channels = [], []
    for j in range(count):
        a_rot = out.add(turns[:, j, :].astype(np.float32), _FLOAT, "VEC4")
        samplers.append({"input": a_time, "output": a_rot, "interpolation": "LINEAR"})
        channels.append({"sampler": len(samplers) - 1, "target": {"node": j, "path": "rotation"}})
    a_root = out.add(roots.astype(np.float32), _FLOAT, "VEC3")
    samplers.append({"input": a_time, "output": a_root, "interpolation": "LINEAR"})
    channels.append({"sampler": len(samplers) - 1, "target": {"node": root, "path": "translation"}})

    nodes = []
    for j in range(count):
        node = {"name": names[j], "translation": [float(x) for x in offsets[j]]}
        kids = [i for i, p in enumerate(parents) if p == j]
        if kids:
            node["children"] = kids
        nodes.append(node)
    mesh_node = count
    nodes.append({"name": mesh_name, "mesh": 0, "skin": 0})
    gltf = {
        "asset": {"version": "2.0", "generator": "GraphCode take writer %s" % WRITER_VERSION},
        "scene": 0,
        "scenes": [{"name": "take", "nodes": [root, mesh_node]}],
        "nodes": nodes,
        "meshes": [{"name": mesh_name, "primitives": [{
            "attributes": {"POSITION": a_pos, "NORMAL": a_nrm, "TEXCOORD_0": a_uv,
                           "JOINTS_0": a_jnt, "WEIGHTS_0": a_wgt},
            "indices": a_idx, "mode": 4}]}],
        "skins": [{"name": mesh_name + "_skeleton", "inverseBindMatrices": a_ibm, "skeleton": root,
                   "joints": list(range(count))}],
        "animations": [{"name": "take", "samplers": samplers, "channels": channels}],
        "accessors": out.accessors,
        "bufferViews": out.views,
        "buffers": [{"byteLength": len(out.data)}],
    }
    text = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    text += b" " * (-len(text) % 4)
    binary = bytes(out.data) + b"\0" * (-len(out.data) % 4)
    total = 12 + 8 + len(text) + 8 + len(binary)
    return (struct.pack("<III", _GLB_MAGIC, 2, total) + struct.pack("<II", len(text), _CHUNK_JSON) + text
            + struct.pack("<II", len(binary), _CHUNK_BIN) + binary)


def read_glb(path):
    """(gltf dict, binary chunk bytes) of a .glb; raises ValueError on a malformed file."""
    with open(path, "rb") as f:
        data = f.read()
    if len(data) < 20:
        raise ValueError("too short for a glb")
    magic, version, length = struct.unpack_from("<III", data, 0)
    if magic != _GLB_MAGIC or version != 2 or length != len(data):
        raise ValueError("not a glTF 2 binary of the right length")
    size, kind = struct.unpack_from("<II", data, 12)
    if kind != _CHUNK_JSON:
        raise ValueError("first chunk is not JSON")
    gltf = json.loads(data[20:20 + size].decode("utf-8"))
    binary = b""
    at = 20 + size
    if at < len(data):
        bsize, bkind = struct.unpack_from("<II", data, at)
        if bkind != _CHUNK_BIN:
            raise ValueError("second chunk is not BIN")
        binary = data[at + 8:at + 8 + bsize]
    return gltf, binary


_NUMPY_TYPE = {_FLOAT: np.float32, _UBYTE: np.uint8, _USHORT: np.uint16, _UINT: np.uint32}
_WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def read_accessor(gltf, binary, index):
    """An accessor's data as a numpy array [count, width] (tightly packed views only, as this writer makes)."""
    acc = gltf["accessors"][index]
    view = gltf["bufferViews"][acc["bufferView"]]
    dtype = np.dtype(_NUMPY_TYPE[acc["componentType"]]).newbyteorder("<")
    width = _WIDTH[acc["type"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    flat = np.frombuffer(binary, dtype=dtype, count=acc["count"] * width, offset=start)
    return flat.reshape(acc["count"], width)


def quaternion_matrices(q):
    """[..., 4] quaternions (x, y, z, w) to [..., 3, 3] rotation matrices."""
    q = np.asarray(q, dtype=np.float64)
    x, y, z, w = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    m = np.empty(q.shape[:-1] + (3, 3))
    m[..., 0, 0] = 1 - 2 * (y * y + z * z)
    m[..., 0, 1] = 2 * (x * y - z * w)
    m[..., 0, 2] = 2 * (x * z + y * w)
    m[..., 1, 0] = 2 * (x * y + z * w)
    m[..., 1, 1] = 1 - 2 * (x * x + z * z)
    m[..., 1, 2] = 2 * (y * z - x * w)
    m[..., 2, 0] = 2 * (x * z - y * w)
    m[..., 2, 1] = 2 * (y * z + x * w)
    m[..., 2, 2] = 1 - 2 * (x * x + y * y)
    return m


def matrix_quaternions(m):
    """[..., 3, 3] rotation matrices to [..., 4] unit quaternions (x, y, z, w), w >= 0."""
    m = np.asarray(m, dtype=np.float64)
    shape = m.shape[:-2]
    m = m.reshape(-1, 3, 3)
    q = np.empty((m.shape[0], 4))
    trace = m[:, 0, 0] + m[:, 1, 1] + m[:, 2, 2]
    for i in range(m.shape[0]):
        r, t = m[i], trace[i]
        if t > 0:
            s = 2.0 * np.sqrt(1.0 + t)
            q[i] = [(r[2, 1] - r[1, 2]) / s, (r[0, 2] - r[2, 0]) / s, (r[1, 0] - r[0, 1]) / s, 0.25 * s]
        elif r[0, 0] > r[1, 1] and r[0, 0] > r[2, 2]:
            s = 2.0 * np.sqrt(1.0 + r[0, 0] - r[1, 1] - r[2, 2])
            q[i] = [0.25 * s, (r[0, 1] + r[1, 0]) / s, (r[0, 2] + r[2, 0]) / s, (r[2, 1] - r[1, 2]) / s]
        elif r[1, 1] > r[2, 2]:
            s = 2.0 * np.sqrt(1.0 + r[1, 1] - r[0, 0] - r[2, 2])
            q[i] = [(r[0, 1] + r[1, 0]) / s, 0.25 * s, (r[1, 2] + r[2, 1]) / s, (r[0, 2] - r[2, 0]) / s]
        else:
            s = 2.0 * np.sqrt(1.0 + r[2, 2] - r[0, 0] - r[1, 1])
            q[i] = [(r[0, 2] + r[2, 0]) / s, (r[1, 2] + r[2, 1]) / s, 0.25 * s, (r[1, 0] - r[0, 1]) / s]
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    q[q[:, 3] < 0] *= -1.0
    return q.reshape(shape + (4,))


def written_places(joints, root_places, local_turns):
    """[T, J, 3] joint places rebuilt from the values exactly as the .glb holds them (float32)."""
    names, parents, offsets, _, root = _check_joints(joints)
    turns = _continuous_unit_quaternions(local_turns).astype(np.float32).astype(np.float64)
    offsets = offsets.astype(np.float32).astype(np.float64)
    roots = np.asarray(root_places, dtype=np.float64).astype(np.float32).astype(np.float64)
    frames, count = turns.shape[0], len(names)
    local = quaternion_matrices(turns)
    world_rot = np.zeros((frames, count, 3, 3))
    world_pos = np.zeros((frames, count, 3))
    done = [False] * count

    def solve(j):
        if done[j]:
            return
        p = parents[j]
        if p == -1:
            world_rot[:, j] = local[:, j]
            world_pos[:, j] = roots
        else:
            solve(p)
            world_rot[:, j] = world_rot[:, p] @ local[:, j]
            world_pos[:, j] = world_pos[:, p] + world_rot[:, p] @ offsets[j]
        done[j] = True

    for j in range(count):
        solve(j)
    return world_pos


def _write_atomic(path, payload):
    tmp = path + ".part"
    with open(tmp, "wb") as f:
        f.write(payload)
    os.replace(tmp, path)


def write_take(path_stem, joints, root_places, local_turns, fps, meta, joint_places=None):
    """Write <path_stem>.glb, then <path_stem>.json (last: a take without its .json is unfinished); returns paths."""
    if not isinstance(meta, dict):
        raise ValueError("meta must be the take.json body (a dict)")
    frames = int(np.asarray(local_turns).shape[0])
    fk_error_mm = None
    if joint_places is not None:
        given = np.asarray(joint_places, dtype=np.float64)
        rebuilt = written_places(joints, root_places, local_turns)
        if given.shape != rebuilt.shape:
            raise ValueError("joint_places must be %s; it is %s" % (list(rebuilt.shape), list(given.shape)))
        fk_error_mm = float(np.max(np.linalg.norm(rebuilt - given, axis=-1))) * 1000.0
        if not fk_error_mm <= MAX_FK_ERROR_MM:
            raise ValueError("the written turns miss the generator's own joint places by %.2f mm (over %.0f mm); "
                             "the take was not written" % (fk_error_mm, MAX_FK_ERROR_MM))
        fk_error_mm = round(fk_error_mm, 4)
    contacts = meta.get("contacts")
    if isinstance(contacts, dict) and "frames" in contacts:
        if len(contacts["frames"]) != frames:
            raise ValueError("contacts has %d frames; the motion has %d" % (len(contacts["frames"]), frames))
        width = len(contacts.get("parts", []))
        if any(len(row) != width for row in contacts["frames"]):
            raise ValueError("every contacts frame needs one value per part (%d)" % width)
    glb = build_glb(joints, root_places, local_turns, fps, mesh_name=str(meta.get("body") or "body"))
    body = dict(meta)
    body["fps"] = fps
    body["frames"] = frames
    check = dict(body.get("check") or {})
    check["fk_max_error_mm"] = fk_error_mm
    body["check"] = check
    folder = os.path.dirname(os.path.abspath(path_stem))
    os.makedirs(folder, exist_ok=True)
    glb_path = os.path.abspath(path_stem + ".glb")
    json_path = os.path.abspath(path_stem + ".json")
    _write_atomic(glb_path, glb)
    _write_atomic(json_path, (json.dumps(body, indent=2) + "\n").encode("utf-8"))
    return glb_path, json_path
