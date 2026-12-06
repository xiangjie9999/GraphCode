"""GraphCode motion generator: the protocol server base (protocol 1). Python standard library only.

A generator adapter subclasses GeneratorServer, overrides status() and generate(request, folder), and calls
run(MyServer). The base serves, on 127.0.0.1 only:

  GET  /v1/status    200 always while up: the subclass's status() with "protocol", "state", "error" and
                     "takes_dir" filled in ("busy" while a generate runs).
  POST /v1/generate  one request at a time. Checks, in order: Host is 127.0.0.1:<port> or localhost:<port>; a JSON
                     object; the generator is ready (503 loading, 500 failed); not busy (409); every field other than
                     "id" is listed in status()["takes"] (400 "this generator does not take 'keys'"); "id" is 16 to 64
                     lower-case hex; prompt, frames (2..max_frames), seed and samples are well formed. The prompt may
                     be "" (a motion with no words); while status says "text": false only a blank prompt is taken
                     (400 no_text_sentence otherwise). Status carries "text" (true unless the subclass says).
                     Contract 2 (4.5): "keys", "ends" and "path", when listed in takes, are checked against status
                     "joints", "part_joints", "max_keys", "max_part_keys" and "body", one sentence per refusal.
                     Then it calls generate(request, <takes_dir>/<id>) and answers {"takes": [...], "seconds_taken": s}.

Every refusal or failure is {"error": "<one sentence>"}: 400 refused, 409 busy, 503 loading, 500 generator failed.

Arguments: --port (0 picks a free one), --takes-dir (default "takes" under the working folder), --parent-pid (exit
when that process is gone), --idle-minutes (default 30; exit after that long with no request; 0 never).
When listening it prints one line to stdout:  GC_GENERATOR_LISTENING http://127.0.0.1:<port>
"""

import argparse
import hashlib
import json
import math
import os
import re
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PROTOCOL = 1
SERVER_BASE_VERSION = "0.1.0"
LISTENING_PREFIX = "GC_GENERATOR_LISTENING"
MAX_BODY_BYTES = 1 << 20
MAX_SAMPLES = 16
ID_PATTERN = re.compile(r"^[0-9a-f]{16,64}$")
# Contract 2's parts (4.5: key poses, the held ends, a ground path); taken only by a server that lists them in takes.
RESERVED_PARTS = ("keys", "ends", "path")
UNIT_TOLERANCE = 1e-3      # a turn is a unit quaternion within this


class Refusal(Exception):
    """A request the generator does not take: answered with `status` and the sentence."""

    def __init__(self, sentence, status=400):
        Exception.__init__(self, sentence)
        self.sentence = sentence
        self.status = status


DEFAULT_SEED = 1
DEFAULT_SAMPLES = 1


def canonical_float(value):
    """A float as the hash writes it (4.5, pinned): rounded to 6 decimals, no exponent, trailing zeros and point
    dropped, -0 written 0. So 1.0 -> "1", 0.25 -> "0.25", 1/6 -> "0.166667", -0.0 -> "0"."""
    if not math.isfinite(value):
        raise ValueError("a request number is not finite")
    return format(round(value, 6) + 0.0, ".6f").rstrip("0").rstrip(".")


def canonical_json(value):
    """The hash's canonical text: exactly json.dumps(value, sort_keys=True, separators=(",", ":"),
    ensure_ascii=False) for strings, integers, true/false/null, lists and objects, with every float written by
    canonical_float (4.4 r2 and 4.5)."""
    if value is None or isinstance(value, bool) or isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return canonical_float(value)
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(canonical_json(v) for v in value) + "]"
    if isinstance(value, dict):
        for k in value:
            if not isinstance(k, str):
                raise ValueError("a request object key is not text")
        return "{" + ",".join(json.dumps(k, ensure_ascii=False) + ":" + canonical_json(value[k])
                              for k in sorted(value)) + "}"
    raise ValueError("a request value is not JSON: %r" % (value,))


def gc_request_id(request, generator, model, fps):
    """The take's identity (contract 4.4, pinned r2; floats 4.5), the reference the engine's C++ matches.

    The first 16 hex characters of SHA-256 over the UTF-8 of canonical_json({generator, model, prompt, frames, fps,
    seed, samples}): sorted keys, no spaces, no ASCII escaping; all seven keys always present, seed and samples filled
    with 1 when the request leaves them out. Contract 2 parts (keys, ends, path) join the hash when present. Floats
    are rounded to 6 decimals and written without exponent or trailing zeros (canonical_float); for a request with no
    float this is exactly json.dumps(..., sort_keys=True, separators=(",", ":"), ensure_ascii=False).
    Test vectors both languages read: Tests/gc_request_id_vectors.json.
    """
    parts = {"generator": generator, "model": model, "fps": fps,
             "prompt": request["prompt"], "frames": request["frames"],
             "seed": request.get("seed", DEFAULT_SEED), "samples": request.get("samples", DEFAULT_SAMPLES)}
    for key in RESERVED_PARTS:
        if key in request:
            parts[key] = request[key]
    return hashlib.sha256(canonical_json(parts).encode("utf-8")).hexdigest()[:16]


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value):
    return (_is_int(value) or isinstance(value, float)) and math.isfinite(value)


def _numbers(value, count):
    return isinstance(value, list) and len(value) == count and all(_is_number(v) for v in value)


class _Pose(object):
    """How a pose is named in a sentence: 'key 2' / "key 2's", 'the held start' / "the held start's"."""

    def __init__(self, name):
        self.name = name
        self.owner = name + "'s"


def check_contract2(request, st):
    """Contract 2's request checks (4.5), driven by the status fields: joints, part_joints, max_keys, max_part_keys,
    body. Raises Refusal with the contract's sentence; a check whose status field is absent is skipped. `frames` is
    already checked. Order: keys (each in turn), ends, the held ends against the keys, the counts, path."""
    frames = request.get("frames")
    if not _is_int(frames) or frames < 2:
        raise Refusal("the request needs 'frames', a whole number of at least 2")
    last = frames - 1
    joints = st.get("joints")
    joint_set = set(joints) if isinstance(joints, list) else None
    part_joints = st.get("part_joints")
    body = st.get("body") or "this generator's body"

    def check_pose(who, pose, allowed):
        for field in pose:
            if field not in allowed:
                raise Refusal("%s has '%s'; it takes %s" % (who.name, field, ", ".join("'%s'" % a for a in allowed)))
        if not _numbers(pose.get("root"), 3):
            raise Refusal("%s needs 'root', the root joint's place [x, y, z] in metres" % who.name)
        turns = pose.get("turns")
        if not isinstance(turns, dict):
            raise Refusal("%s needs 'turns', every joint's turn [x, y, z, w] by the joint's name" % who.name)
        if joint_set is not None:
            for name in turns:
                if name not in joint_set:
                    raise Refusal("%s names '%s', which is not a joint of %s" % (who.name, name, body))
            for name in joints:
                if name not in turns:
                    raise Refusal("%s has no turn for '%s'" % (who.name, name))
        for name, q in turns.items():
            if not _numbers(q, 4) or abs(math.sqrt(sum(c * c for c in q)) - 1.0) > UNIT_TOLERANCE:
                raise Refusal("%s turn for '%s' is not a unit quaternion" % (who.owner, name))

    # keys
    keys = request.get("keys", [])
    if not isinstance(keys, list):
        raise Refusal("'keys' must be a list of key poses")
    whole_frames, part_frames, seen = [], [], set()
    for i, key in enumerate(keys):
        who = _Pose("key %d" % i)
        if not isinstance(key, dict):
            raise Refusal("key %d must be an object with 'frame', 'root' and 'turns'" % i)
        f = key.get("frame")
        if not _is_int(f):
            raise Refusal("key %d needs 'frame', a whole number" % i)
        if not 0 <= f <= last:
            raise Refusal("key %d is at frame %d, outside the clip (frames 0 to %d)" % (i, f, last))
        if f in seen:
            raise Refusal("two keys are at frame %d" % f)
        seen.add(f)
        if "joints" in key:
            parts = key["joints"]
            if not isinstance(parts, list) or not parts or not all(isinstance(p, str) for p in parts):
                raise Refusal("key %d's 'joints' must be a list of the part names it pins" % i)
            for p in parts:
                if joint_set is not None and p not in joint_set:
                    raise Refusal("key %d names '%s', which is not a joint of %s" % (i, p, body))
                if isinstance(part_joints, list) and p not in part_joints:
                    raise Refusal("key %d's part '%s' is not one this generator takes (%s)"
                                  % (i, p, ", ".join(part_joints)))
            if len(set(parts)) != len(parts):
                raise Refusal("key %d names a part twice" % i)
            part_frames.append(f)
        else:
            whole_frames.append(f)
        check_pose(who, key, ("frame", "joints", "root", "turns"))

    # ends
    holds = {"start": 0, "end": 0}
    if "ends" in request:
        ends = request["ends"]
        if not isinstance(ends, dict) or not ends:
            raise Refusal("'ends' must be an object with 'start', 'end' or both")
        for side in ends:
            if side not in holds:
                raise Refusal("'ends' has '%s'; it takes 'start' and 'end'" % side)
        for side in ("start", "end"):
            if side not in ends:
                continue
            who = _Pose("the held " + side)
            pose = ends[side]
            if not isinstance(pose, dict):
                raise Refusal("%s must be an object with 'root' and 'turns'" % who.name)
            hold = pose.get("hold", 1)
            if not _is_int(hold) or hold < 1:
                raise Refusal("%s 'hold' must be a whole number of frames, at least 1" % who.owner)
            holds[side] = hold
            check_pose(who, pose, ("hold", "root", "turns"))
        if holds["start"] + holds["end"] > frames:
            raise Refusal("the held ends cover more than the clip")
        for i, key in enumerate(keys):
            f = key["frame"]
            if holds["start"] and f <= holds["start"] - 1:
                raise Refusal("the held start (frames 0 to %d) and key %d (frame %d) overlap"
                              % (holds["start"] - 1, i, f))
            if holds["end"] and f >= frames - holds["end"]:
                raise Refusal("the held end (frames %d to %d) and key %d (frame %d) overlap"
                              % (frames - holds["end"], last, i, f))

    # the counts: the held frames are whole-body keys and also part keys (both hands and both feet)
    held = holds["start"] + holds["end"]
    max_keys, max_part = st.get("max_keys"), st.get("max_part_keys")
    if _is_int(max_keys) and len(whole_frames) + held > max_keys:
        raise Refusal("keys has %d whole-body keyed frames (with the held ends); this generator takes at most %d"
                      % (len(whole_frames) + held, max_keys))
    if _is_int(max_part) and len(part_frames) + held > max_part:
        raise Refusal("keys has %d part-keyed frames (with the held ends); this generator takes at most %d"
                      % (len(part_frames) + held, max_part))

    # path
    if "path" in request:
        path = request["path"]
        if not isinstance(path, list):
            raise Refusal("'path' must be a list of points, each {\"frame\", \"at\"}")
        seen = set()
        for i, point in enumerate(path):
            if not isinstance(point, dict):
                raise Refusal("path point %d must be an object with 'frame' and 'at'" % i)
            for field in point:
                if field not in ("frame", "at", "facing"):
                    raise Refusal("path point %d has '%s'; it takes 'frame', 'at' and 'facing'" % (i, field))
            f = point.get("frame")
            if not _is_int(f):
                raise Refusal("path point %d needs 'frame', a whole number" % i)
            if not 0 <= f <= last:
                raise Refusal("path point %d is at frame %d, outside the clip" % (i, f))
            if f in seen:
                raise Refusal("two path points are at frame %d" % f)
            seen.add(f)
            if not _numbers(point.get("at"), 2):
                raise Refusal("path point %d needs 'at', the root's ground point [x, z] in metres" % i)
            if "facing" in point:
                facing = point["facing"]
                if not _numbers(facing, 2) or math.hypot(facing[0], facing[1]) < 1e-9:
                    raise Refusal("path point %d's 'facing' must be a ground direction [x, z] of non-zero length" % i)


class GeneratorServer(object):
    """Override status() and generate(request, folder); optionally add_arguments(parser) and load()."""

    adapter_version = "0.1.0"
    # The 400 sentence for a prompt with words while status says "text": false. A subclass may name its own setup.
    no_text_sentence = ("this generator's text encoder is not installed, so it takes only an empty prompt (\"\"); "
                        "finish its setup to use words")

    def __init__(self, args):
        self.args = args
        self.takes_dir = os.path.abspath(args.takes_dir)
        self.state = "ready"          # a subclass that loads sets "loading", then "ready" or "failed"
        self.error = None
        self._run_lock = threading.Lock()
        self._last_activity = time.monotonic()
        self._activity_lock = threading.Lock()
        self.port = None

    # ---- to override -------------------------------------------------------------------------------------------
    @classmethod
    def add_arguments(cls, parser):
        """Add the generator's own command-line arguments."""

    def load(self):
        """Called once on a background thread after the port is bound; set self.state when done."""

    def status(self):
        """The generator's status fields (4.2) other than protocol, state, error and takes_dir."""
        raise NotImplementedError

    def generate(self, request, folder):
        """Make the takes for a checked request into `folder`; return [{"glb": path, "json": path}, ...].
        Raise Refusal for a request it cannot do; any other exception is answered as a 500 failure."""
        raise NotImplementedError

    # ---- helpers for subclasses --------------------------------------------------------------------------------
    def take_meta(self, request, sample):
        """The parts of take.json every generator writes the same way (4.3)."""
        st = self.status()
        sent = dict((k, v) for k, v in request.items() if k != "id")
        return {
            "take": 1,
            "sample": sample,
            "generator": {"name": st.get("generator"), "version": st.get("generator_version"),
                          "model": st.get("model"), "adapter": self.adapter_version},
            "request": sent,
            "id": request["id"],
            "body": st.get("body"),
            "forward": st.get("forward"),
        }

    # ---- the protocol ------------------------------------------------------------------------------------------
    def busy(self):
        return self._run_lock.locked()

    def touch(self):
        with self._activity_lock:
            self._last_activity = time.monotonic()

    def idle_seconds(self):
        with self._activity_lock:
            return time.monotonic() - self._last_activity

    def full_status(self):
        st = dict(self.status())
        st["protocol"] = PROTOCOL
        state = self.state
        if state == "ready" and self.busy():
            state = "busy"
        st["state"] = state
        st["error"] = self.error if state == "failed" else None
        st["takes_dir"] = self.takes_dir
        st.setdefault("text", True)
        return st

    def check_request(self, request, st):
        if not isinstance(request, dict):
            raise Refusal("the request must be a JSON object")
        takes = list(st.get("takes") or [])
        for key in request:
            if key != "id" and key not in takes:
                raise Refusal("this generator does not take '%s'" % key)
        rid = request.get("id")
        if not isinstance(rid, str) or not ID_PATTERN.match(rid):
            raise Refusal("the request needs an 'id' of 16 to 64 lower-case hex characters (the request's hash)")
        if "prompt" in takes:
            # [r3] "" is a motion with no words. A generator whose status says "text": false (no text encoder)
            # takes only that; a prompt with words is refused with no_text_sentence.
            prompt = request.get("prompt")
            if not isinstance(prompt, str):
                raise Refusal("the request needs a 'prompt', the text of the motion (\"\" for a motion with no words)")
            if prompt.strip() and st.get("text") is False:
                raise Refusal(self.no_text_sentence)
        if "frames" in takes:
            frames = request.get("frames")
            if not _is_int(frames) or frames < 2:
                raise Refusal("the request needs 'frames', a whole number of at least 2")
            limit = st.get("max_frames")
            if _is_int(limit) and frames > limit:
                raise Refusal("frames %d is more than this generator's longest motion, %d frames" % (frames, limit))
        if "seed" in request and not _is_int(request["seed"]):
            raise Refusal("'seed' must be a whole number")
        if "samples" in request:
            samples = request["samples"]
            if not _is_int(samples) or not 1 <= samples <= MAX_SAMPLES:
                raise Refusal("'samples' must be a whole number from 1 to %d" % MAX_SAMPLES)
        if any(part in request for part in RESERVED_PARTS):
            check_contract2(request, st)

    def handle_generate(self, request):
        """(http status, answer dict) for a parsed request body."""
        if self.state == "loading":
            return 503, {"error": "the generator is still loading; try again when its status says ready"}
        if self.state == "failed":
            return 500, {"error": "the generator failed to start: %s" % (self.error or "no reason given")}
        if not self._run_lock.acquire(False):
            return 409, {"error": "the generator is busy with another request; try again when it finishes"}
        try:
            self.touch()
            st = self.full_status()
            try:
                self.check_request(request, st)
            except Refusal as refusal:
                return refusal.status, {"error": refusal.sentence}
            folder = os.path.join(self.takes_dir, request["id"])
            started = time.monotonic()
            try:
                os.makedirs(folder, exist_ok=True)
                takes = self.generate(request, folder)
            except Refusal as refusal:
                return refusal.status, {"error": refusal.sentence}
            except MemoryError:
                traceback.print_exc()
                return 500, {"error": "the generator failed: out of memory"}
            except Exception as exc:   # every other failure is one sentence for a person
                traceback.print_exc()
                sentence = str(exc).strip() or exc.__class__.__name__
                return 500, {"error": "the generator failed: %s" % sentence}
            return 200, {"takes": takes, "seconds_taken": round(time.monotonic() - started, 3)}
        finally:
            self.touch()
            self._run_lock.release()


def _make_handler(gen):
    class Handler(BaseHTTPRequestHandler):
        server_version = "GraphCodeGenerator/" + SERVER_BASE_VERSION

        def log_message(self, fmt, *args):
            if getattr(gen.args, "verbose", False):
                BaseHTTPRequestHandler.log_message(self, fmt, *args)

        def _answer(self, code, body):
            payload = json.dumps(body).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def _host_ok(self):
            host = (self.headers.get("Host") or "").strip().lower()
            return host in ("127.0.0.1:%d" % gen.port, "localhost:%d" % gen.port)

        def do_GET(self):
            gen.touch()
            if not self._host_ok():
                return self._answer(400, {"error": "this server answers only 127.0.0.1:%d or localhost:%d"
                                          % (gen.port, gen.port)})
            if self.path.split("?")[0] != "/v1/status":
                return self._answer(404, {"error": "no such address; this server answers GET /v1/status and "
                                          "POST /v1/generate"})
            self._answer(200, gen.full_status())

        def do_POST(self):
            gen.touch()
            if not self._host_ok():
                return self._answer(400, {"error": "this server answers only 127.0.0.1:%d or localhost:%d"
                                          % (gen.port, gen.port)})
            if self.path.split("?")[0] != "/v1/generate":
                return self._answer(404, {"error": "no such address; this server answers GET /v1/status and "
                                          "POST /v1/generate"})
            try:
                length = int(self.headers.get("Content-Length") or "-1")
            except ValueError:
                length = -1
            if length < 0:
                return self._answer(400, {"error": "the request needs a Content-Length"})
            if length > MAX_BODY_BYTES:
                return self._answer(400, {"error": "the request is larger than 1 MB"})
            raw = self.rfile.read(length)
            try:
                request = json.loads(raw.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                return self._answer(400, {"error": "the request is not JSON in UTF-8"})
            code, body = gen.handle_generate(request)
            self._answer(code, body)

        do_PUT = do_DELETE = do_PATCH = lambda self: self._answer(
            405, {"error": "this server answers GET /v1/status and POST /v1/generate"})

    return Handler


def _parent_gone_waiter(pid):
    """A function that returns True once process `pid` has ended (never kills or signals it)."""
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel32.WaitForSingleObject.restype = wintypes.DWORD
        kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        synchronize = 0x00100000
        handle = kernel32.OpenProcess(synchronize, False, pid)
        if not handle:
            return lambda: True
        return lambda: kernel32.WaitForSingleObject(handle, 0) == 0   # WAIT_OBJECT_0: the process ended

    def gone():
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        except PermissionError:
            return False
        return False
    return gone


def _watch(gen, httpd, parent_gone, idle_seconds):
    while True:
        time.sleep(0.5)
        reason = None
        if parent_gone is not None and parent_gone():
            reason = "the parent process has ended"
        elif idle_seconds > 0 and not gen.busy() and gen.idle_seconds() > idle_seconds:
            reason = "no request for %g minutes" % (idle_seconds / 60.0)
        if reason:
            sys.stderr.write("GraphCode generator stopping: %s\n" % reason)
            sys.stderr.flush()
            httpd.shutdown()
            return


def build_parser(server_cls):
    parser = argparse.ArgumentParser(description=(server_cls.__doc__ or "GraphCode motion generator").strip())
    parser.add_argument("--port", type=int, default=47860, help="port on 127.0.0.1 (0 picks a free one)")
    parser.add_argument("--takes-dir", default="takes", help="folder the takes are written under, one folder per id")
    parser.add_argument("--parent-pid", type=int, default=0, help="exit when this process is gone")
    parser.add_argument("--idle-minutes", type=float, default=30.0, help="exit after this long with no request; 0 never")
    parser.add_argument("--verbose", action="store_true", help="log every request to stderr")
    server_cls.add_arguments(parser)
    return parser


def run(server_cls, argv=None):
    args = build_parser(server_cls).parse_args(argv)
    gen = server_cls(args)
    os.makedirs(gen.takes_dir, exist_ok=True)
    parent_gone = None
    if args.parent_pid:
        parent_gone = _parent_gone_waiter(args.parent_pid)
        if parent_gone():
            sys.stderr.write("GraphCode generator not started: process %d is not running\n" % args.parent_pid)
            return 3
    try:
        httpd = ThreadingHTTPServer(("127.0.0.1", args.port), _make_handler(gen))
    except OSError as exc:
        sys.stderr.write("GraphCode generator not started: port %d on 127.0.0.1 is not free (%s)\n"
                         % (args.port, exc))
        return 3
    httpd.daemon_threads = True
    gen.port = httpd.server_address[1]
    gen.touch()
    threading.Thread(target=gen.load, name="load", daemon=True).start()
    threading.Thread(target=_watch, args=(gen, httpd, parent_gone, args.idle_minutes * 60.0),
                     name="watch", daemon=True).start()
    sys.stdout.write("%s http://127.0.0.1:%d\n" % (LISTENING_PREFIX, gen.port))
    sys.stdout.flush()
    try:
        httpd.serve_forever(poll_interval=0.25)
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0
