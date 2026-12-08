"""GraphCode motion generator adapter for FlowHMR (motion from a filmed video), protocol 1 with the video request.

The video request as the lead RULED it on 7 Dec (Docs/Drafts/MoveGen1/video-input-design.md, section a).

Run with the Python of the user's FlowHMR install (its own environment), from its repository folder:

    <env>\\python.exe gc_generator_flowhmr.py --port 47861 --takes-dir <folder>
        [--flowhmr-dir .] [--ckpt checkpoints/flowhmr_latest/flowhmr_latest.ckpt] [--work-dir work]
        [--video-root <folder> ...] [--detector yolox|yolo26m] [--camera-backend auto|pi4|vggt|simplevo]
        [--postprocess on|off] [--device auto|cuda|cuda:N]

What it takes (POST /v1/generate; status "input": "video"):
  id            the request's hash (the engine's; this server checks its form only)
  video         an absolute path to a video file on this machine; never an upload. Its first bytes must be a video's.
                (--video-root, off by default, is this adapter's own extra fence; staying inside the project is the
                engine's check.)
  video_sha256  the file's SHA-256 (64 lower-case hex); a file whose content differs is refused.
  start         first frame, at status fps: the video as displayed (after its rotation tag), resampled by time to
                30 fps, frame k at k / 30 s; default 0
  frames        how many frames (2 .. max_frames); REQUIRED
  person        [x, y]: the person whose box holds that picture point (fractions of the width and height from the
                top-left) on frame `start`; a point in no box is refused, naming the nearest; absent: the model's pick
  camera        "fixed" or "moving" (default "moving"); "moving" with no camera model installed is refused with the fix
  seed, samples as protocol 1 (sample i uses seed + i)

The model runs on frames 0 .. start + frames - 1 only, in an adapter-private work folder per (video digest, person,
camera, seed, last frame). The asked frames are cut from its motion (its frame 0 is the person's first tracked frame)
and written as the take (contract 4.3) by gc_smplh_take on the one SMPL-H body, "smplh52", its bone lengths from the
user's own body model file (assets/body_models/smplh/neutral/model.npz in the FlowHMR folder). That body and every
take are made on the user's machine; nothing derived from that file is shipped. Nothing is downloaded: HF_HUB_OFFLINE
is 1 unless the caller set it.
"""

import hashlib
import json
import os
import re
import sys
import time
import traceback

_HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (_HERE, os.path.join(os.path.dirname(_HERE), "Common")):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

import gc_smplh_take as smplh  # noqa: E402
from gc_generator_server import (DEFAULT_SAMPLES, DEFAULT_SEED, ID_PATTERN, MAX_SAMPLES, GeneratorServer,  # noqa: E402
                                 Refusal, canonical_json, run)
from gc_take_writer import write_take  # noqa: E402

ADAPTER_VERSION = "0.1.0"
GENERATOR = "flowhmr"
DEFAULT_CKPT = os.path.join("checkpoints", "flowhmr_latest", "flowhmr_latest.ckpt")
BODY_MODEL = os.path.join("assets", "body_models", "smplh", "neutral", "model.npz")
FPS = 30                          # the model transcodes every video to 30 fps (run_v2m_demo_generation.py)
MAX_FRAMES = 900                  # 30 s, the model's own web default (docs/params.md)
SAM_CHUNK_FREE_GIB = 12            # auto body-pass chunk: 16 frames with this much free on the card, else 8 (measured 8 Dec)
TAKES = ["video", "video_sha256", "start", "frames", "person", "camera", "seed", "samples"]
CAMERAS = ("fixed", "moving")
VIDEO_EXTS = (".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v")   # the model's own list (VIDEO_EXTS)
SHA256 = re.compile(r"^[0-9a-f]{64}$")
# Files the model needs, relative to its folder (run_v2m_demo_generation.REQUIRED_FILES), then the chosen detector's and
# moving camera's weights (flowhmr/utils/perception_options.py DETECTOR_WEIGHTS, CAMERA_WEIGHTS, read at 269e76c).
NEEDED = ["ckpts/sam-3d-body-dinov3/model.ckpt", "ckpts/sam-3d-body-dinov3/assets/mhr_model.pt",
          "assets/body_models/smplh/neutral/model.npz", "assets/body_models/smpl_neutral_J_regressor.pt"]
DETECTORS = {"yolox": "ckpts/yolox/yolox_l.pth", "yolo26m": "ckpts/yolo26m/yolo26m.pt"}
CAMERA_BACKENDS = {"pi4": "ckpts/pi4/model.safetensors", "vggt": "ckpts/vggt-omega/vggt_omega_1b_512.pt",
                   "simplevo": None}       # simplevo: no weights, needs pycolmap


# ---- the video request -------------------------------------------------------------------------------------------
def video_request_id(request, generator, model, fps):
    """The take identity for a video request (RULED 7 Dec, design note a; the engine owns the hash): the first 16 hex
    of SHA-256 over canonical_json({generator, model, fps, video_sha256, start, frames, person, camera, seed,
    samples}), every key present (person null when absent, camera "moving", start 0, seed and samples 1). The path is
    not in it: a moved or renamed file keeps its takes."""
    parts = {"generator": generator, "model": model, "fps": fps,
             "video_sha256": request["video_sha256"], "start": request.get("start", 0),
             "frames": request["frames"], "person": request.get("person"),
             "camera": request.get("camera", "moving"),
             "seed": request.get("seed", DEFAULT_SEED), "samples": request.get("samples", DEFAULT_SAMPLES)}
    return hashlib.sha256(canonical_json(parts).encode("utf-8")).hexdigest()[:16]


def file_sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def looks_like_video(path):
    """True when the file's first bytes are an MP4/MOV/M4V ('ftyp', or a QuickTime atom), Matroska/WebM or AVI."""
    with open(path, "rb") as f:
        head = f.read(16)
    if len(head) < 12:
        return False
    if head[4:8] in (b"ftyp", b"moov", b"mdat", b"wide", b"free", b"skip"):
        return True
    if head[:4] == b"\x1a\x45\xdf\xa3":
        return True
    return head[:4] == b"RIFF" and head[8:12] == b"AVI "


def _real(path):
    return os.path.normcase(os.path.realpath(os.path.abspath(path)))


def under_root(path, roots):
    """True when the resolved `path` is inside one of the resolved `roots` (links followed on both sides)."""
    real = _real(path)
    for root in roots:
        base = _real(root)
        try:
            if os.path.commonpath([real, base]) == base and real != base:
                return True
        except ValueError:          # another drive
            continue
    return False


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _fraction(v):
    return (_is_int(v) or isinstance(v, float)) and 0.0 <= v <= 1.0


def check_video_request(request, st, roots):
    """The video request's checks (design note a), one sentence per refusal, in order: form, fields, id, the file."""
    if not isinstance(request, dict):
        raise Refusal("the request must be a JSON object")
    takes = list(st.get("takes") or [])
    for key in request:
        if key != "id" and key not in takes:
            if key == "prompt":
                raise Refusal("this generator makes motion from a video and takes no 'prompt'; send 'video'")
            raise Refusal("this generator does not take '%s'" % key)
    rid = request.get("id")
    if not isinstance(rid, str) or not ID_PATTERN.match(rid):
        raise Refusal("the request needs an 'id' of 16 to 64 lower-case hex characters (the request's hash)")
    video = request.get("video")
    if not isinstance(video, str) or not video.strip():
        raise Refusal("the request needs 'video', the absolute path of a video file on this machine")
    if not os.path.isabs(video) or video.startswith("\\\\") or video.startswith("//"):
        raise Refusal("'video' must be an absolute path on this machine's own drives, not '%s'" % video)
    sha = request.get("video_sha256")
    if not isinstance(sha, str) or not SHA256.match(sha):
        raise Refusal("the request needs 'video_sha256', the video file's SHA-256 as 64 lower-case hex characters")
    start = request.get("start", 0)
    if not _is_int(start) or start < 0:
        raise Refusal("'start' must be a whole frame number, 0 or more")
    limit = st.get("max_frames")
    if "frames" not in request:
        raise Refusal("the request needs 'frames', how many frames of the video to take from 'start'")
    frames = request["frames"]
    if not _is_int(frames) or frames < 2:
        raise Refusal("'frames' must be a whole number of at least 2")
    if _is_int(limit) and frames > limit:
        raise Refusal("frames %d is more than this generator's longest motion, %d frames" % (frames, limit))
    if "person" in request:
        at = request["person"]
        if not isinstance(at, list) or len(at) != 2 or not all(_fraction(v) for v in at):
            raise Refusal("'person' must be [x, y], a point on the picture at frame 'start', each from 0 to 1 of its "
                          "width and height from the top-left corner")
    camera = request.get("camera", "moving")
    cameras = list(st.get("cameras") or CAMERAS)
    if camera not in CAMERAS:
        raise Refusal("'camera' must be \"fixed\" or \"moving\", not %s" % json.dumps(camera))
    if camera not in cameras:
        raise Refusal("this install has no camera model, so it cannot follow a moving camera; if the camera did not "
                      "move, write camera=fixed (\"camera\": \"fixed\"), else add the camera model in its setup")
    if "seed" in request and not _is_int(request["seed"]):
        raise Refusal("'seed' must be a whole number")
    if "samples" in request:
        samples = request["samples"]
        if not _is_int(samples) or not 1 <= samples <= MAX_SAMPLES:
            raise Refusal("'samples' must be a whole number from 1 to %d" % MAX_SAMPLES)
    # The file, last: outside the roots (when this adapter was given any) is refused before its existence is told.
    if roots and not under_root(video, roots):
        raise Refusal("the video %s is outside the folders this generator reads (%s); put it in the project's folder"
                      % (video, "; ".join(roots)))
    if not os.path.isfile(video):
        raise Refusal("there is no video file at %s" % video)
    if not video.lower().endswith(VIDEO_EXTS) or not looks_like_video(video):
        raise Refusal("%s is not a video this generator reads (%s)" % (video, ", ".join(VIDEO_EXTS)))
    if file_sha256(video) != sha:
        raise Refusal("the video %s changed after the request was made (its SHA-256 is not the request's); build again"
                      % video)


def person_key(person, start):
    """The work folder's name part for a person choice: 'auto' or 's<start>-<x>-<y>' (x, y to 0.001); the point is
    on frame `start`, so the same point on another frame may be another person."""
    if not person:
        return "auto"
    return "s%d-%03d-%03d" % (start, int(round(person[0] * 1000)), int(round(person[1] * 1000)))


def work_key(request):
    """The adapter-private work folder for one run: (video digest, person, camera, seed, last frame run)."""
    start = request.get("start", 0)
    return "%s-%s-%s-seed%d-to%d" % (request["video_sha256"][:16], person_key(request.get("person"), start),
                                     request.get("camera", "moving"), request.get("seed", DEFAULT_SEED),
                                     start + request["frames"] - 1)


def box_holds(box, at, size):
    """True when the picture point `at` (fractions) is inside `box` (x1, y1, x2, y2 pixels) of a `size` (w, h) picture."""
    x, y = at[0] * size[0], at[1] * size[1]
    return box[0] <= x <= box[2] and box[1] <= y <= box[3]


def box_distance(box, at, size):
    """How far the picture point `at` is outside `box`, in fractions of the picture (0 inside): the gap's length with
    x over the width and y over the height."""
    x, y = at[0] * size[0], at[1] * size[1]
    dx = max(box[0] - x, 0.0, x - box[2]) / size[0]
    dy = max(box[1] - y, 0.0, y - box[3]) / size[1]
    return (dx * dx + dy * dy) ** 0.5


def pick_person(candidates, at, frame, size):
    """The index among the model's offered persons whose box holds the point on `frame`, the nearest box centre among
    several. Never picks a box the point is not in: raises Refusal naming the nearest box and its distance.
    candidates: the model's list ({"frames": [...], "boxes": [[x1, y1, x2, y2], ...]})."""
    best, best_d = None, None
    near, near_d = None, None
    for i, c in enumerate(candidates):
        frames = list(c.get("frames") or [])
        if frame not in frames:
            continue
        box = c["boxes"][frames.index(frame)]
        gap = box_distance(box, at, size)
        if near is None or gap < near_d:
            near, near_d = box, gap
        if gap > 0.0:
            continue
        cx, cy = (box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0
        d = (cx - at[0] * size[0]) ** 2 + (cy - at[1] * size[1]) ** 2
        if best is None or d < best_d:
            best, best_d = i, d
    if best is not None:
        return best
    if near is None:
        raise Refusal("the model follows no person on frame %d, where 'person' (%.2f, %.2f) points" % (frame, at[0], at[1]))
    raise Refusal("no person the model follows is at (%.2f, %.2f) on frame %d; the nearest is in the box from "
                  "(%.2f, %.2f) to (%.2f, %.2f), %.2f of the picture away"
                  % (at[0], at[1], frame, near[0] / size[0], near[1] / size[1], near[2] / size[0], near[3] / size[1],
                     near_d))


def _git_commit(repo):
    """The commit a git checkout is at, read from its .git folder without running git; None if unknown."""
    git = os.path.join(repo, ".git")
    if os.path.isfile(git):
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


class FlowHMRGenerator(GeneratorServer):
    """GraphCode motion generator: FlowHMR, motion from a filmed video (protocol 1, video request)."""

    adapter_version = ADAPTER_VERSION

    @classmethod
    def add_arguments(cls, parser):
        parser.add_argument("--flowhmr-dir", default=".", help="the FlowHMR folder (its repository root)")
        parser.add_argument("--ckpt", default=None, help="checkpoint (default %s under the FlowHMR folder)" % DEFAULT_CKPT)
        parser.add_argument("--body-model", default=None,
                            help="the user's SMPL-H model.npz (default %s under the FlowHMR folder)" % BODY_MODEL)
        parser.add_argument("--video-root", action="append", default=[],
                            help="optional, off by default: read videos only inside this folder (repeat for several)")
        parser.add_argument("--work-dir", default="work", help="the model's own work files, one folder per run")
        parser.add_argument("--detector", choices=sorted(DETECTORS), default="yolox",
                            help="the person detector (default yolox; yolo26m's weights are AGPL)")
        parser.add_argument("--camera-backend", choices=["auto"] + sorted(CAMERA_BACKENDS), default="auto",
                            help="the moving-camera path: auto takes pi4 when its weights are there, else simplevo "
                                 "when pycolmap is installed, else none (camera=fixed only)")
        parser.add_argument("--postprocess", choices=["on", "off"], default="off",
                            help="the model's contact clean-up (RGBMocap; off by default, as the model's own)")
        parser.add_argument("--device", default="auto", help="auto (cuda when present), cuda, cuda:N or cpu")
        parser.add_argument("--sam-chunk-size", default="auto",
                            help="frames per body pass of the model: auto (16 when the card has %d GiB free or more "
                                 "at the request, else 8, as beside an open editor) or a whole number from 1"
                                 % SAM_CHUNK_FREE_GIB)

    def __init__(self, args):
        GeneratorServer.__init__(self, args)
        self.state = "loading"
        self.flowhmr_dir = os.path.abspath(args.flowhmr_dir)
        self.ckpt = os.path.abspath(args.ckpt or os.path.join(self.flowhmr_dir, DEFAULT_CKPT))
        self.body_model_path = os.path.abspath(args.body_model or os.path.join(self.flowhmr_dir, BODY_MODEL))
        self.video_roots = [os.path.abspath(r) for r in args.video_root]
        self.work_dir = os.path.abspath(args.work_dir)
        self.model_name = os.path.splitext(os.path.basename(self.ckpt))[0]
        self.version = "unknown"
        self.device = None
        self.body = None
        self.engine = None
        self.cameras = ["fixed"]
        self.camera_backend = None
        self.load_seconds = None

    # ---- loading -----------------------------------------------------------------------------------------------
    def load(self):
        started = time.monotonic()
        try:
            os.environ.setdefault("HF_HUB_OFFLINE", "1")
            if not os.path.isfile(self.body_model_path):
                raise RuntimeError("the SMPL-H body model is not at %s: register at https://mano.is.tue.mpg.de/, "
                                   "download the extended SMPL+H model and put its neutral model.npz there"
                                   % self.body_model_path)
            self.body = smplh.load_body_model(self.body_model_path)
            self.version = _git_commit(self.flowhmr_dir) or "unknown"
            self.load_engine()
            self.load_seconds = round(time.monotonic() - started, 2)
            sys.stderr.write("FlowHMR ready in %.1f s (%s on %s; cameras %s)\n"
                             % (self.load_seconds, self.model_name, self.device, ", ".join(self.cameras)))
            sys.stderr.flush()
            self.state = "ready"
        except Exception as exc:
            traceback.print_exc()
            self.error = "FlowHMR could not be loaded: %s" % (str(exc).strip() or exc.__class__.__name__)
            self.state = "failed"

    def load_engine(self):
        """The model, once, warm: FlowHMR's own V2MInferenceEngine as its command line builds it."""
        needed = NEEDED + [DETECTORS[self.args.detector]]
        missing = [n for n in needed if not os.path.isfile(os.path.join(self.flowhmr_dir, n))]
        if not os.path.isfile(self.ckpt):
            missing.insert(0, os.path.relpath(self.ckpt, self.flowhmr_dir))
        if missing:
            raise RuntimeError("its files are missing (its setup puts them there): %s" % ", ".join(missing))
        self.camera_backend = self.moving_camera()
        self.cameras = ["fixed", "moving"] if self.camera_backend else ["fixed"]
        import torch
        device = self.args.device
        if device == "auto":
            device = "cuda" if torch.cuda.is_available() else "cpu"
        if device.startswith("cuda:"):
            torch.cuda.set_device(device)
        os.chdir(self.flowhmr_dir)                 # the model's body-model and asset paths are relative to its folder
        if self.flowhmr_dir not in sys.path:
            sys.path.insert(0, self.flowhmr_dir)
        from flowhmr.pipeline.v2m_inference import V2MInferenceEngine
        sibling = os.path.join(os.path.dirname(self.ckpt), "config.yml")
        model_cfg = sibling if os.path.isfile(sibling) else os.path.join(self.flowhmr_dir, "configs", "base",
                                                                         "model_basic05B.yml")
        self.engine = V2MInferenceEngine.build(ckpt=self.ckpt, model_cfg_path=model_cfg, device=device,
                                               postprocess=self.args.postprocess == "on",
                                               detector_backend=self.args.detector)
        self.device = str(device)

    def moving_camera(self):
        """The moving-camera backend this install has, or None (then only camera=fixed is taken)."""
        import importlib.util

        def present(name):
            weight = CAMERA_BACKENDS[name]
            if weight is None:
                return importlib.util.find_spec("pycolmap") is not None
            return os.path.isfile(os.path.join(self.flowhmr_dir, weight))

        choice = self.args.camera_backend
        if choice != "auto":
            if not present(choice):
                raise RuntimeError("the camera backend %s is not installed (%s)"
                                   % (choice, CAMERA_BACKENDS[choice] or "pycolmap"))
            return choice
        for name in ("pi4", "simplevo"):
            if present(name):
                return name
        return None

    def sam_chunk_size(self):
        """Frames per body pass: the number given, or auto: 16 with SAM_CHUNK_FREE_GIB free on the card at this
        request, else 8 (measured 8 Dec beside an open editor: chunk 8 peaked at 15.3 of 16.3 GB)."""
        given = str(getattr(self.args, "sam_chunk_size", "auto"))
        if given != "auto":
            return max(1, int(given))
        try:
            import torch
            if self.device and self.device.startswith("cuda") and torch.cuda.is_available():
                free, _ = torch.cuda.mem_get_info(torch.device(self.device))
                return 16 if free >= SAM_CHUNK_FREE_GIB * (1 << 30) else 8
        except Exception:
            pass
        return 8

    # ---- the protocol ------------------------------------------------------------------------------------------
    def status(self):
        return {"generator": GENERATOR, "generator_version": self.version, "adapter_version": self.adapter_version,
                "model": self.model_name, "device": self.device or "none", "body": smplh.BODY, "fps": FPS,
                "max_frames": MAX_FRAMES, "forward": smplh.FORWARD, "repeatable": False,
                "takes": list(TAKES), "input": "video", "text": False,
                "cameras": list(self.cameras),
                "joints": list(smplh.JOINTS),
                # extra fields (the engine ignores them):
                "postprocess": self.args.postprocess == "on", "detector": self.args.detector,
                "camera_backend": self.camera_backend,
                "work_dir": self.work_dir, "load_seconds": self.load_seconds}

    def check_request(self, request, st):
        check_video_request(request, st, self.video_roots)

    def run_model(self, video, work, person, start, last_frame, camera, seed):
        """One run of the model on video frames 0 .. last_frame: (motion .npz path, the person's tracked frames
        [first, last] of the video at 30 fps, the picked person's note). `person` is a picture point on frame `start`.
        The model's own files stay in `work`. The model asks `person_selector` only when it offers two people or
        more; with one, the point is checked against that person's box after the run."""
        size = None
        picked = {"how": "the model's own pick", "at": None}

        def selector(result, candidates, default):
            if not person:
                return default
            nonlocal size
            size = _picture_size(video)
            chosen = pick_person(candidates, person, start, size)
            picked["how"] = "track %d" % candidates[chosen]["track_id"]
            return chosen

        self.engine.process_video(video, work, seed=seed, static_camera=camera == "fixed",
                                  camera_backend=self.camera_backend or "static", max_frames=last_frame + 1,
                                  person_selector=selector, sam_chunk_size=self.sam_chunk_size())
        stem = os.path.splitext(os.path.basename(video))[0]
        sub = os.path.join(work, stem)
        name = "%s_seed%d%s.npz" % (stem, seed, "" if self.engine.postprocess is not None else "_origin")
        npz = os.path.join(sub, name)
        if not os.path.isfile(npz):
            raise RuntimeError("the model wrote no motion (%s is missing)" % npz)
        with np.load(os.path.join(sub, stem + "_bbox.npz")) as data:
            first, last = (int(v) for v in data["start_end"][:2])
            boxes = np.asarray(data["bbox"], dtype=np.float64)
        if person and first <= start <= last:
            size = size or _picture_size(video)
            only = [{"track_id": 0, "frames": list(range(first, last + 1)), "boxes": boxes[:, :4].tolist()}]
            pick_person(only, person, start, size)          # refuses, naming the box, when the point is not in it
        # Which person was followed, said as a point: the centre of their box on frame `start`, as fractions of the
        # picture (the engine's note names it, above all when the model picked).
        if first <= start <= last and start - first < len(boxes):
            size = size or _picture_size(video)
            box = boxes[start - first]
            picked["at"] = [round((box[0] + box[2]) / 2.0 / size[0], 3), round((box[1] + box[3]) / 2.0 / size[1], 3)]
        return npz, (first, last), picked

    def generate(self, request, folder):
        video = request["video"]
        start = request.get("start", 0)
        person = request.get("person")
        camera = request.get("camera", "moving")
        seed = request.get("seed", DEFAULT_SEED)
        frames = request["frames"]
        written = []
        for i in range(request.get("samples", DEFAULT_SAMPLES)):
            started = time.monotonic()
            work = os.path.join(self.work_dir, work_key(dict(request, seed=seed + i)))
            os.makedirs(work, exist_ok=True)
            npz, (first, last), picked = self.run_model(video, work, person, start, start + frames - 1, camera,
                                                        seed + i)
            motion = smplh.read_motion(npz)
            if motion["frames"] != last - first + 1:
                raise RuntimeError("the model's motion has %d frames for the %d frames it tracked"
                                   % (motion["frames"], last - first + 1))
            # The motion's frame 0 is the person's first tracked frame (the bbox file's start_end): offset by it.
            if start < first or start + frames - 1 > last:
                raise Refusal("the person is followed from frame %d to %d of the video (at %d fps); the request asks "
                              "for frames %d to %d" % (first, last, FPS, start, start + frames - 1))
            take = smplh.build_take(motion, self.body, first=start - first, count=frames)
            meta = self.take_meta(request, i)
            meta["body"] = take["body"]
            meta.update(take["meta"])
            meta["source"].update({"video": video, "video_sha256": request["video_sha256"],
                                   "tracked_frames": [first, last], "person": picked, "camera": camera,
                                   "motion_file": npz})
            meta["missed"] = []
            glb, js = write_take(os.path.join(folder, "take_%02d" % i), take["joints"], take["root_places"],
                                 take["local_turns"], take["fps"], meta, joint_places=take["joint_places"])
            written.append({"glb": glb, "json": js})
            sys.stderr.write("FlowHMR sample %d: %d frames in %.2f s\n" % (i, frames, time.monotonic() - started))
            sys.stderr.flush()
        return written


def _picture_size(video):
    """(width, height) in pixels, read with OpenCV (installed with the model)."""
    import cv2
    cap = cv2.VideoCapture(video)
    try:
        w, h = cap.get(cv2.CAP_PROP_FRAME_WIDTH), cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    finally:
        cap.release()
    if not (w > 0 and h > 0):
        raise RuntimeError("the video's picture size cannot be read: %s" % video)
    return float(w), float(h)


def main(argv=None):
    return run(FlowHMRGenerator, argv)


if __name__ == "__main__":
    sys.exit(main())
