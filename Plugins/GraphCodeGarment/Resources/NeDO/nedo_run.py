"""nedo_run.py - GraphCode Garment's bridge to NeDO (one clip, offline).

python nedo_run.py --in <dir> --out <dir> [--nedo <NeDO source dir>]

IN (Unreal units: centimetres, Z up, Unreal's axes):
  (or the same arrays as garment_rest.npy, garment_faces.npy, garment_held.npy, body_faces.npy, body_frames.npy, body_laid.npy,
   body_fps.npy: what Garment's bake writes)
  garment.npz  rest  (P,3) float32  the simulation sheet as laid (one sheet, zero thickness)
               faces (T,3) int32
               held  (H,)  int32    points that follow the body (hang(from=)'s side); bound to the body's nearest triangle at frame 0
               start (P,3) float32  optional: the sheet skinned to clip frame 0 (its own bone weights, as Chaos starts it); given,
                                    the cloth starts there and the body holds frame 0 through the settle (laid is not used)
  body.npz     faces  (BT,3) int32
               frames (F,BV,3) float32  the skinned body every clip frame
               laid   (BV,3)   float32  the body in the pose the garment was built on (its rest was laid on this);
                                        the settle moves the body from it to clip frame 0. Missing: frame 0 is used, with a warning
               fps    ()  float
  settings.json (optional) any of: density (kg/m2), tri_ke, tri_ka, edge_ke, friction, cloth_friction, body_contact_cm,
               query_cm, filter_rings, iterations, attachment_stiffness, damping_rate (1/s), cuda_graph, settle_s, checkpoint, step_hz (300),
               close_folds (true: NeDO's collider has no skin under skin, see close_folds below). Missing keys take the recipe below.
               "fabric": {weight g/m2, stretch %, stiffness cm, friction, thickness mm} (fabric()'s own numbers, a pair or one value)
               infers the material and iterations (from_fabric); a key given beside it is declared and wins.
OUT:
  positions.npy (F,P,3) float32 cm, the cloth at every clip frame (after the settle)
  settled.npy   (P,3)   float32 cm, the cloth at clip frame 0 (after the settle; for a clip played twice, the kept pass's first frame)
  report.json   solver, settings used, seconds, steps, stretch p99/max over the clip, warnings; over_face (cloth thrown over the face),
                attempt and tried (an unsound solve is solved again, up to settings' tries, 3; --attempt is the runner's own), total_seconds;
                body.folds (skin closed under skin), inside_body (against NeDO's collider; under_drawn_skin_* against the drawn skin)
ENV: GC_NEDO_KEEP=1 keeps the rollout, a copy of the input (--out/in) and a refused solve's cloth (unsound_<attempt>.npy), to study it.
CACHE: a result is kept under --cache/<digest of inputs, settings, runner, weights>; the same inputs return it (report cached:true). --fresh runs anyway.
EXIT: 0 done; 2 NeDO cannot run here (no CUDA GPU or not installed): use Chaos; 1 failed (report.json says why: every try came apart or
      threw the cloth over the face, or the run failed): use Chaos.
"""
import argparse, json, subprocess, sys, time, shutil
from pathlib import Path
import numpy as np

# recipe = the 9 Dec sweep's best on the flared skirt run (wool, NeDO's default contact reach, damping 4/s)
RECIPE = dict(density=0.35, tri_ke=20.0, tri_ka=40.0, edge_ke=0.003, friction=0.6, cloth_friction=0.6,
              body_contact_cm=1.5, query_cm=2.0, filter_rings=2, iterations=10, attachment_stiffness=1000.0, damping_rate=4.0, cuda_graph=True, settle_s=1.0,
              travel=0.0, loop='auto', loop_blend_s=0.4, tries=3, step_hz=300, start='laid_first', close_folds=True,
              checkpoint='checkpoints/2026-12-05.pt')

a = argparse.ArgumentParser()
a.add_argument('--in', dest='inp', required=True); a.add_argument('--out', required=True)
a.add_argument('--nedo', default=str(Path(__file__).resolve().parent / 'vendor' / 'nedo'))   # shipped in the plugin
a.add_argument('--cache', default='')   # kept results, default %LOCALAPPDATA%/GraphCode/NeDO/cache/<digest>
a.add_argument('--fresh', action='store_true')   # run even when a kept result matches (the new result replaces it)
a.add_argument('--attempt', type=int, default=1)   # set by the runner itself when it solves again (see unsound())
a = a.parse_args()
inp, out, src = Path(a.inp).resolve(), Path(a.out).resolve(), Path(a.nedo).resolve()
out.mkdir(parents=True, exist_ok=True)
report = dict(solver='nedo', warnings=[])


def finish(code, **kw):
    report.update(kw); json.dump(report, open(out / 'report.json', 'w'), indent=1); sys.exit(code)


try:
    import torch, warp as wp
    wp.config.quiet = True; wp.init()
    if not (torch.cuda.is_available() and wp.is_cuda_available()): finish(2, error='no CUDA GPU')
except ImportError as e:
    finish(2, error=f'NeDO not installed: {e}')
if not (src / 'infer.py').exists(): finish(2, error=f'NeDO source not found at {src}')

given = json.load(open(inp / 'settings.json')) if (inp / 'settings.json').exists() else {}
def load_inputs(inp):
    """garment.npz + body.npz, or the same arrays as .npy files (garment_rest.npy, ..., body_fps.npy): what Garment's bake writes."""
    if (inp / 'garment.npz').exists():
        g = np.load(inp / 'garment.npz'); b = np.load(inp / 'body.npz')
        return dict(g), dict(b)
    g = {k: np.load(inp / f'garment_{k}.npy') for k in ('rest', 'faces', 'held', 'start') if k != 'start' or (inp / 'garment_start.npy').exists()}
    b = {k: np.load(inp / f'body_{k}.npy') for k in ('faces', 'frames', 'laid', 'fps') if (inp / f'body_{k}.npy').exists()}
    return g, b


g, b = load_inputs(inp)
R, F, held = g['rest'].astype(np.float32), g['faces'].astype(np.int64), np.unique(g['held'].astype(np.int64))
# The sheet NeDO solves has no degenerate triangle: a near-zero triangle gives its edges an unbounded force and the whole cloth blew
# apart in the settle (10 Dec: the core cloak, two triangles of 2e-7 cm2 against a 2.07 cm2 median, every edge torn by frame 0). Points
# joined by an edge under 2 % of the median edge are welded (only what is degenerate: a graded hem keeps its rows), faces left with a repeated point or under 1 % of the median area are
# dropped; each of the bake's points is written back from the point it was welded to (or, if its faces all went, the nearest kept).
R0 = R
_e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); _l = np.linalg.norm(R[_e[:, 0]] - R[_e[:, 1]], axis=1)
_root = np.arange(len(R))
def _find(i):
    while _root[i] != i: _root[i] = _root[_root[i]]; i = _root[i]
    return i
for _p, _q in _e[_l < 0.02 * np.median(_l)]:
    ra, rc = _find(_p), _find(_q)
    if ra != rc: _root[max(ra, rc)] = min(ra, rc)
_rep = np.array([_find(i) for i in range(len(R))]); Fw = _rep[F]
Fw = Fw[(Fw[:, 0] != Fw[:, 1]) & (Fw[:, 1] != Fw[:, 2]) & (Fw[:, 0] != Fw[:, 2])]
if not len(Fw): finish(2, error='the sheet has no face NeDO can solve')
_t = R[Fw]; _a = 0.5 * np.linalg.norm(np.cross(_t[:, 1] - _t[:, 0], _t[:, 2] - _t[:, 0]), axis=1); Fw = Fw[_a >= 0.01 * np.median(_a)]
_, _k = np.unique(np.sort(Fw, 1), axis=0, return_index=True); Fw = Fw[np.sort(_k)]
KEEP = np.unique(Fw); _ix = -np.ones(len(R), np.int64); _ix[KEEP] = np.arange(len(KEEP))
BACK = _ix[_rep]                                                   # each of the bake's points -> the solved point it reads
if (BACK < 0).any():
    from scipy.spatial import cKDTree
    _lost = np.where(BACK < 0)[0]; BACK[_lost] = cKDTree(R[KEEP]).query(R[_lost])[1]
if len(KEEP) != len(R) or len(Fw) != len(F):
    report['warnings'].append(f'sheet cleaned for NeDO: {len(R) - len(KEEP)} of {len(R)} points welded or dropped, {len(F) - len(Fw)} of {len(F)} faces dropped (degenerate)')
R, F, held = R[KEEP], _ix[Fw], np.unique(BACK[held])


def from_fabric(fab, R, F):
    """fabric()'s measured numbers -> NeDO's material, every value inferred (the owner: 'one stiffness number alone is not
    enough, some settings needs infer or declared, not fixed'). NeDO's cloth is isotropic: warp/weft pairs are averaged.
    Measured 9 Dec on the flared wool skirt: NeDO is stable at real-fabric stiffness far past its trained range (tri_ke
    5-25 N/m), and 30 iterations bring the free cloth's stretch to p99 4.6 % (10 iterations: 8.7 %)."""
    out, notes = {}, []
    mean = lambda v: float(np.mean(v)) if isinstance(v, (list, tuple)) else float(v)
    if 'weight' in fab: out['density'] = mean(fab['weight']) / 1000.0                       # g/m2 -> kg/m2
    if 'stretch' in fab:                                                                       # E100: strain (%) under 100 N/m
        et = 100.0 / max(mean(fab['stretch']) / 100.0, 1e-4); nu = 0.3                         # tensile stiffness, N/m
        out['tri_ke'] = et / (2 * (1 + nu)); out['tri_ka'] = et * nu / (1 - nu * nu)
        notes.append(f'stretch {fab["stretch"]} % -> tensile {et:.0f} N/m (mu {out["tri_ke"]:.0f}, lambda {out["tri_ka"]:.0f}); shear= not used (isotropic)')
        if out['tri_ke'] > 25: out['iterations'] = 30; notes.append('stiffer than NeDO was trained on (tri_ke 5-25): 30 iterations')
    if 'stiffness' in fab:                                                                     # bending length c (cm) -> rigidity B = w g c^3
        w = out.get('density', RECIPE['density']); c = mean(fab['stiffness']) / 100.0
        B = w * 9.81 * c ** 3
        t = R[F] / 100.0; e = np.linalg.norm(t[:, 1] - t[:, 0], axis=1); a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
        h = float(np.median(2 * a / np.maximum(e, 1e-9)))                                      # hinge spacing ~ triangle height
        # NeDO's hinge energy is 0.5 edge_ke L theta^2 (vendor nedo/config.py); a plate's is 0.5 B kappa^2 over the hinge's strip, theta = kappa d.
        # Measured, not derived (10 Dec, Peirce's cantilever on NeDO: a strip with overhang 2c droops 41.5 deg): edge_ke = B / h gives the set
        # bending length within 2 % at 0.4-1.9 cm triangles and 2.4-8 cm bending lengths; the 1.5 B / h derived before bent every cloth 1.10-1.17x
        # its bending length (1.5x too rigid), whatever the stretch or iterations.
        # A sheet draws no fold narrower than about three hinges; a cloth whose bending length is shorter wrinkles at the triangles' own
        # scale instead, a sheet of creases (10 Dec, the wool skirt's 2.66 cm on 1.93 cm hinges: ~1,000 of 7,859 hinges past 60 deg a run
        # frame; at the floor, 181, its hem 9 not 156, the stretch unchanged). The bending length is raised to the sheet's floor, a note says so.
        floor = 3.0 * h
        if c < floor:
            notes.append(f'bending length {c * 100:.2f} cm is under what the sheet can fold ({floor * 100:.2f} cm, 3 hinges): bent as {floor * 100:.2f} cm')
            B = w * 9.81 * floor ** 3
        out['edge_ke'] = B / h; notes.append(f'stiffness {fab["stiffness"]} cm -> B {B:.2e} N m, edge_ke {out["edge_ke"]:.4f} at {h * 100:.2f} cm hinges')
    if 'friction' in fab: out['friction'] = out['cloth_friction'] = mean(fab['friction'])
    # The cloth keeps 1.5 cm off the body at least: a bake fits the recording to bones within about 1.2 cm, and the leg rounds keep 1.5 cm
    # (measured 10 Dec, skirt run: at NeDO's own 0.5 cm, 10.9 % of the free sheet came within 1.5 cm of the legs and the fitted skirt
    # went 4.4 cm into them; at 1.5 cm, 2.4 % and the sheet's stretch unchanged). A thick fabric keeps half its wall more.
    if 'thickness' in fab: out['body_contact_cm'] = max(RECIPE['body_contact_cm'], mean(fab['thickness']) / 20.0 + 0.2)
    return out, notes


s = dict(RECIPE)
if 'fabric' in given:
    inferred, notes = from_fabric(given['fabric'], R, F); s.update(inferred); report['inferred'] = dict(inferred, notes=notes)
# The cloth keeps off itself by one hinge spacing (here ~1.9 cm), and looks for contacts 2.5 times as far: at NeDO's own 2 mm, a running
# skirt (its hem ~1 cm a 1/300 s step) passed through itself and stayed tangled - 144-236 of 8,035 edges through the sheet every frame of
# the run, against 0-2 at 2 cm, the stretch and the solve's time unchanged (10 Dec, the core skirt on the MetaHuman run).
_t = R[F]; _e = np.linalg.norm(_t[:, 1] - _t[:, 0], axis=1)
_h = float(np.median(np.linalg.norm(np.cross(_t[:, 1] - _t[:, 0], _t[:, 2] - _t[:, 0]), axis=1) / np.maximum(_e, 1e-9)))
s['cloth_contact_cm'] = round(_h, 2)
s.update({k: v for k, v in given.items() if k != 'fabric'})                                   # a declared value wins over an inferred one
if 'query_cm' not in given: s['query_cm'] = max(s['query_cm'], 2.5 * s['cloth_contact_cm'])
report['settings'] = s

# A bake's result is kept by its inputs: NeDO runs are not bitwise repeatable (GPU summation order), so the same garment, body,
# settings, runner and weights give back the stored cloth, never a fresh run that differs by millimetres.
import hashlib, os
h = hashlib.sha256()
for d in (g, b):                                                  # the arrays, so .npz and .npy inputs of the same cloth agree
    for k in sorted(d):
        v = np.ascontiguousarray(d[k]); h.update(k.encode()); h.update(str(v.dtype).encode()); h.update(str(v.shape).encode()); h.update(v.tobytes())
for f in (Path(__file__).resolve(), src / s['checkpoint']): h.update(f.read_bytes())
h.update(json.dumps(s, sort_keys=True).encode()); digest = h.hexdigest()[:32]
report['digest'] = digest
cache = Path(a.cache) if a.cache else Path(os.environ.get('LOCALAPPDATA', Path.home())) / 'GraphCode' / 'NeDO' / 'cache'
hit = cache / digest
if hit.is_dir() and (hit / 'positions.npy').exists() and not a.fresh:
    for n in ('positions.npy', 'settled.npy', 'start.npy'):
        (out / n).unlink(missing_ok=True)
        if (hit / n).exists(): shutil.copyfile(hit / n, out / n)
    kept = json.load(open(hit / 'report.json')); kept.update(cached=True); report.clear(); report.update(kept); finish(0)
BF, BX, fps = b['faces'].astype(np.int64), b['frames'].astype(np.float32), float(b['fps'])
if 'laid' in b: LAID = b['laid'].astype(np.float32)
else: LAID = BX[0]; report['warnings'].append('no laid body pose: the settle starts on clip frame 0, so the cloth may start inside the body')
# The body's travel over the ground (a clip with root motion, e.g. Move's run carries 11.7 m in its pelvis) is taken out before the
# solve and put back after: the cloth is solved in the frame that travels with the body, smoothed over 0.2 s so a stride's sway
# stays in. NeDO's damping is absolute, so a body that leaves the settle at 4.7 m/s drags the cloth back as if into a gale
# (measured 10 Dec: edge stretch p99 3.5x at frame 20). `travel` is the share of it the cloth feels (0: none, 1: all of it).
C = BX[:, :, :2].mean(1).astype(np.float64)                       # each frame's horizontal centre, cm
sig = 0.2 * fps; k = np.arange(-int(3 * sig) - 1, int(3 * sig) + 2); w = np.exp(-0.5 * (k / max(sig, 1e-6)) ** 2); w /= w.sum()
Cp = np.pad(C, ((len(k) // 2, len(k) // 2), (0, 0)), mode='reflect', reflect_type='odd')   # the travel carried on at its own pace past both ends
Cs = np.stack([np.convolve(Cp[:, d], w, mode='valid') for d in range(2)], 1)
TRAVEL = ((1.0 - float(s['travel'])) * (Cs - Cs[0])).astype(np.float32)   # (F, 2) cm taken out of the body, put back on the cloth
BX = BX.copy(); BX[:, :, :2] -= TRAVEL[:, None]
report['travel_cm'] = round(float(np.linalg.norm(Cs[-1] - Cs[0])), 1)
if report['travel_cm'] > 1.0: report['notes'] = [f'the body travels {report["travel_cm"]} cm over the clip: solved in its travelling frame (travel={s["travel"]})']
to_n = lambda p: (p[..., [0, 2, 1]] / 100.0).astype(np.float32)      # Unreal (cm, Z up, left-handed) -> NeDO (m, Y up, right-handed)
to_u = lambda p: (p[..., [0, 2, 1]] * 100.0).astype(np.float32)
# The cloth starts skinned to clip frame 0 when the bake gives that (garment_start), the body standing in frame 0 from the first step:
# moved there from the laid pose instead, the run's legs swept up to 110 cm through the skirt in the settle and left it tangled through
# itself for the whole clip (10 Dec: ~1,200 of 5,298 triangles turned over; settled on a still body, none; a 4 s settle, as many).
START = g['start'].astype(np.float32)[KEEP] if 'start' in g and len(g['start']) == len(R0) else None
if 'start' in g and START is None: report['warnings'].append(f'garment_start has {len(g["start"])} points, the sheet {len(R0)}: started at rest instead')
# start='laid_first' (10 Dec, lanes clothing-lead + garment-anim, blind critic): the laid start looks better where it solves (the core
# cloak's walk kicks forward on the stride, 7.5/10 against 6.5 started skinned; the skirt's run is a clean bell, 7 against 5.5), and the
# skinned start solves where it does not (the cloak's walk 1 of 1 tries against 0 of 3 laid). So the first try starts laid and every
# later try starts skinned; 'skinned' starts every try skinned, 'laid' never does.
# Not every later try, since 11 Dec: the second starts skinned and the third laid again. Skinned to a sprint's first frame a sheet is far
# off its rest lengths (the long coat's edges 0.47 to 2.19 times rest, 15 % of them over 30 % off; the cloak's run 13 %), and at a real
# cloth's stiffness NeDO's first 1/300 s step snaps them all to length at once: the coat's free points moved 11.8 cm at the median and
# 33.8 at most in that one step, against a body contact read once at the step's start, and 69 ended under the skin of a start that had
# none (nothing differs between the body NeDO meets and the one the start was cleaned against; the laid start's first steps put none
# under it). That solve does not recover (24 points inside for 6 frames running, stretch p99 2.03 against 1.45 laid), and the same sheet
# first brought to its rest lengths off the body in small moves ends worse (110 inside all clip). But NeDO's solve is not the same
# twice: of ten laid solves of that run two were refused, each for a skirt that rode up over the back leg and stayed, so a refused
# laid try is worth a second one. The cloak's run still wants its skinned try (laid, it came apart three times in three).
if START is not None and (s['start'] == 'laid' or (s['start'] == 'laid_first' and a.attempt % 2 == 1)): START = None
if START is not None: LAID = BX[0]
report['start'] = 'skinned to clip frame 0' if START is not None else 'rest on the laid pose'
Rn, BXn = to_n(R), to_n(np.concatenate([LAID[None], BX], 0))   # row 0 = laid pose (frame 0 when the cloth starts skinned), rows 1.. = clip
CLIP0 = 1                                                        # the row of BXn that is clip frame 0
C0 = to_n(START) if START is not None else Rn                    # where the cloth starts

# body: weld seam-split points (by frame-0 position), drop degenerate/duplicate faces, orient faces outward (winding test)
_, inv = np.unique(np.round(BXn[0].astype(np.float64) * 1e5).astype(np.int64), axis=0, return_inverse=True); inv = inv.reshape(-1)
rep = np.zeros(inv.max() + 1, dtype=np.int64); rep[inv] = np.arange(len(inv))
BXn = BXn[:, rep]; BF = inv[BF]
BF = BF[(BF[:, 0] != BF[:, 1]) & (BF[:, 1] != BF[:, 2]) & (BF[:, 0] != BF[:, 2])]
_, keep = np.unique(np.sort(BF, 1), axis=0, return_index=True); BF = BF[np.sort(keep)]
X0 = BXn[0]
# Which way a face looks is read on the pose the body was built in, where the least skin lies through skin (a sprint's first frame
# turned 681 faces over, the build pose 333: the test below reads a face under a fold from both its sides as inside).
XO = to_n(b['laid'].astype(np.float32))[rep] if 'laid' in b and len(b['laid']) == len(inv) else X0
mesh = wp.Mesh(points=wp.array(XO, dtype=wp.vec3), indices=wp.array(BF.reshape(-1).astype(np.int32), dtype=wp.int32))


@wp.kernel
def winding(m: wp.uint64, q: wp.array(dtype=wp.vec3), out: wp.array(dtype=float)):
    i = wp.tid(); out[i] = wp.mesh_query_point_sign_winding_number(m, q[i], 1.0e6, 0.5, 2.0).sign


@wp.kernel
def nearest(m: wp.uint64, q: wp.array(dtype=wp.vec3), face: wp.array(dtype=wp.int32), uv: wp.array(dtype=wp.vec2)):
    i = wp.tid(); r = wp.mesh_query_point_no_sign(m, q[i], 1.0e6); face[i] = r.face; uv[i] = wp.vec2(r.u, r.v)


def run(k, q, *outs):
    wp.launch(k, dim=len(q), inputs=[mesh.id, wp.array(q.astype(np.float32), dtype=wp.vec3), *outs])


t = XO[BF]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
c = t.mean(1); so = wp.zeros(len(c), dtype=float); si = wp.zeros(len(c), dtype=float)
run(winding, c + 0.001 * n, so); run(winding, c - 0.001 * n, si); so, si = so.numpy(), si.numpy()
flip = (so < 0) & (si > 0); BF[flip] = BF[flip][:, [0, 2, 1]]
report['body'] = dict(points=int(len(rep)), faces=int(len(BF)), flipped=int(flip.sum()), ambiguous=int((so == si).sum()))

# The body NeDO collides with has no skin under skin. A skinned body's skin passes through itself where a joint closes (a sprint's calf
# against the back of its thigh, a thigh against the belly, an arm against the ribs), and NeDO reads inside and outside by counting the
# skin a ray crosses (Warp's parity sign, nedo/collision/body.py): a cloth point caught where two skins overlap is inside two layers,
# reads as OUTSIDE, and the contact then holds it there, 0.5-2 cm under the drawn skin, until the joint opens. Measured 11 Dec on the
# long coat's run: of the free points truly under the skin, 1,440 of 2,769 point-frames read outside, every one of them two layers deep
# on eight rays out of eight; they are the 10-30 hem points behind each bending knee that failed every solve ("the cloth went inside the
# body"), from a laid start and a skinned one alike. Tried first: the two skins drawn back to meet in the fold's middle read right (4
# misread) but pinch the cloth between two contacts with nowhere to go (13 points inside, 43 under the drawn skin); drawn back further to
# leave a cloth layer's room, the hem still tucks into the knee (10 inside, 41-47 under the drawn skin, the hem check refusing it).
# So the skin under other skin is taken away: on every pose NeDO is given, a skin point that looks out along its normal at the INSIDE of
# other skin is moved onto the nearest skin point that does not (the nearest over the skin's own edges), so what was buried closes to
# nothing along the fold's rim and the collider is the body's outside alone: a joint that closes pushes the cloth out of itself, as flesh
# does. What the build pose itself has under skin (lips, eyelids) stays as built, and only a part that is a twentieth of the body or
# more is treated (an eye, a tooth is left). The drawn body is not changed (the held points ride it, below): this is what NeDO's contact
# meets and what the inside-the-body check reads; the same count against the drawn skin is reported beside it (under_drawn_skin).
@wp.kernel
def under_skin(m: wp.uint64, x: wp.array(dtype=wp.vec3), nrm: wp.array(dtype=wp.vec3), see: float, under: wp.array(dtype=wp.int32)):
    i = wp.tid(); under[i] = 0
    o = wp.mesh_query_ray(m, x[i] + 1.0e-4 * nrm[i], nrm[i], see)
    if o.result and o.sign < 0.0: under[i] = 1                       # other skin's inside face: this point is under it


def close_folds(BXn, XO, BF):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    said = dict(parts=0, frames_closed=0, points_most=0, moved_most_cm=0.0, built_under=0)
    root = np.arange(BXn.shape[1])
    def find(i):
        while root[i] != i: root[i] = root[root[i]]; i = root[i]
        return i
    for a_, b_, c_ in BF:
        ra, rb, rc = find(a_), find(b_), find(c_); m_ = min(ra, rb, rc); root[ra] = root[rb] = root[rc] = m_
    part = np.array([find(i) for i in range(len(root))])[BF[:, 0]]
    for p_ in np.unique(part):
        Fp = BF[part == p_]
        if len(Fp) < 0.05 * len(BF): continue
        said['parts'] += 1
        ids = np.unique(Fp); loc = -np.ones(BXn.shape[1], np.int64); loc[ids] = np.arange(len(ids)); Fl = loc[Fp]; n = len(ids)
        e = np.unique(np.sort(np.concatenate([Fl[:, [0, 1]], Fl[:, [1, 2]], Fl[:, [2, 0]]]), 1), axis=0)
        pts = wp.array(XO[ids], dtype=wp.vec3); m = wp.Mesh(points=pts, indices=wp.array(Fl.reshape(-1).astype(np.int32), dtype=wp.int32))
        def under(X):
            t = X[Fl]; fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); vn = np.zeros_like(X)
            for c in range(3): vn[:, c] = np.bincount(Fl.reshape(-1), np.repeat(fn[:, c], 3), n)
            vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
            pts.assign(X); m.refit(); u = wp.zeros(n, dtype=wp.int32)
            wp.launch(under_skin, dim=n, inputs=[m.id, pts, wp.array(vn.astype(np.float32), dtype=wp.vec3), 0.5, u]); return u.numpy() > 0
        built = under(XO[ids]); said['built_under'] += int(built.sum())
        for f in range(len(BXn)):
            X = BXn[f][ids]; u = under(X) & ~built
            if not u.any(): continue
            # each buried point's nearest point that is not, over the skin's edges as they lie on this pose (one sweep from every open point)
            near = np.where(u[e[:, 0]] | u[e[:, 1]])[0]; ee = e[near]; w = np.linalg.norm(X[ee[:, 0]] - X[ee[:, 1]], axis=1) + 1.0e-9
            G = coo_matrix((np.r_[w, w], (np.r_[ee[:, 0], ee[:, 1]], np.r_[ee[:, 1], ee[:, 0]])), shape=(n, n)).tocsr()
            src = np.unique(ee[~u[ee]])
            if not len(src): continue                                             # nothing of this part is left outside
            d, _, to = dijkstra(G, directed=False, indices=src, min_only=True, return_predecessors=True)
            ok = u & (to >= 0)
            said['moved_most_cm'] = max(said['moved_most_cm'], round(100.0 * float(np.linalg.norm(X[to[ok]] - X[ok], axis=1).max()), 2)) if ok.any() else said['moved_most_cm']
            X[ok] = X[to[ok]]; BXn[f][ids] = X
            said['frames_closed'] += 1; said['points_most'] = max(said['points_most'], int(ok.sum()))
    return said


BXd = BXn.copy()                                                     # the body as drawn (welded): what the held points ride and the cloth is seen against
if s['close_folds']: report['body']['folds'] = close_folds(BXn, XO, BF)
X0 = BXd[0]
mesh = wp.Mesh(points=wp.array(X0, dtype=wp.vec3), indices=wp.array(BF.reshape(-1).astype(np.int32), dtype=wp.int32))

# held points -> the drawn body's nearest triangle at frame 0 (NeDO attachment: barycentric + offset in the triangle's frame). NeDO is
# given the body's points twice over: the collider's first, which its triangles name, then the drawn skin's, which the held points name.
face = wp.zeros(len(held), dtype=wp.int32); uv = wp.zeros(len(held), dtype=wp.vec2)
run(nearest, C0[held], face, uv); face, uv = face.numpy(), uv.numpy()
bary = np.stack((uv[:, 0], uv[:, 1], 1 - uv[:, 0] - uv[:, 1]), 1).astype(np.float32); ids = BF[face]; tt = X0[ids]
e1 = tt[:, 1] - tt[:, 0]; e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
nn = np.cross(e1, tt[:, 2] - tt[:, 0]); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
basis = np.stack((e1, np.cross(nn, e1), nn), -1)
offset = np.einsum('nji,nj->ni', basis, C0[held] - (tt * bary[..., None]).sum(1)).astype(np.float32)

@wp.kernel
def push_out(m: wp.uint64, x: wp.array(dtype=wp.vec3), keep: float, moved: wp.array(dtype=wp.int32)):
    i = wp.tid(); moved[i] = 0
    q = wp.mesh_query_point_sign_winding_number(m, x[i], 1.0e6, 2.0, 0.5)
    if q.result and q.sign < 0.0:                                    # under the skin: back out to where the cloth rests on it
        p = wp.mesh_eval_position(m, q.face, q.u, q.v); d = p - x[i]; l = wp.length(d)
        n = wp.mesh_eval_face_normal(m, q.face)
        if l > 1.0e-6: n = d / l
        x[i] = p + keep * n; moved[i] = 1


# timeline: the body holds clip frame 0 for settle_s (the cloth settles onto it from its laid shape), then the clip plays
settle = max(float(s['settle_s']), 0.05); Fc = len(BX)   # a little settle always: the laid shape is not the clip's first pose
# A clip that loops (its last frame is its first, the travel taken out) is played twice and the second pass kept: the cloth starts the
# kept loop moving as it moves through the loop, not from rest, so the last frame meets the first (the critic, 10 Dec: the run's skirt
# popped on every loop, a smooth cone at frame 0 and flared at the end). loop=auto finds it; true/false says it.
seam_body = float(np.abs(BX[0] - BX[-1]).max())
# within 4 cm: the human walk ends 2.98 cm off its first frame and is a loop; a clip that does not loop (a strike, a turn) ends tens away
looped = (seam_body < 4.0 and Fc > 2) if s['loop'] == 'auto' else bool(s['loop'])
report['loop'] = dict(played_twice=bool(looped), body_seam_cm=round(seam_body, 3))
rows = list(range(CLIP0, CLIP0 + Fc))                             # the rows of BXn the clip plays
if looped: rows = rows + rows[1:]
first = Fc - 1 if looped else 0                                   # the kept pass's first frame, in the played clip
# laid -> clip frame 0 over the first 40 % of the settle, then frame 0 held still for the rest, so the cloth comes to rest on it
times = np.concatenate([[0.0, 0.4 * settle], settle + np.arange(len(rows)) / fps]).astype(np.float64)
rows = [0, CLIP0] + rows
frames = np.concatenate([BXn[rows], BXd[rows]], 1)
case = out / 'case'; case.mkdir(exist_ok=True)
np.savez(case / 'body.npz', vertices=frames.astype(np.float32), body_triangles=BF, timestamps=times)
np.savez(case / 'garment.npz', rest=Rn, triangles=F, cloth_positions=C0, cloth_velocities=np.zeros_like(Rn),
         component_id=np.zeros(len(Rn), dtype=np.int64), cloth_vertex_ids=held, body_vertex_ids=(ids + BXn.shape[1]).astype(np.int64),
         barycentric=bary, local_offset=offset)
dt = 1.0 / min(max(float(s['step_hz']), 60.0), 2400.0)   # NeDO's step, 60-2400 Hz (its training: 1/300 s); 'step_hz' tests another
stride = max(1, int(round(1.0 / (fps * dt))))
if abs(stride * dt * fps - 1.0) > 1e-3: report['warnings'].append(f'clip fps {fps} is not a divisor of {1.0 / dt:g} Hz: frames taken at the nearest save')
plan = dict(base_config=str(src / 'config.yaml'), sequence=str(case),
            material=dict(density=s['density'], tri_ke=s['tri_ke'], tri_ka=s['tri_ka'], edge_ke=s['edge_ke'], friction=s['friction'], cloth_friction=s['cloth_friction']),
            physics=dict(body_contact_radius=s['body_contact_cm'] / 100.0, body_contact_stiffness=2000.0,
                         cloth_contact_radius=s['cloth_contact_cm'] / 100.0, damping_rate=float(s['damping_rate']), dt=dt),
            solver=dict(iterations=int(s['iterations']), query_radius=s['query_cm'] / 100.0, filter_rings=int(s['filter_rings']),
                        cuda_graph=bool(s['cuda_graph']), grid_row_reserve=[256, 512], graph_pair_reserve=[262144, 524288]),
            attachment_stiffness=s['attachment_stiffness'], save_stride=stride, check_stride=max(1, int(round(0.2 / dt))))   # checked every 0.2 s
import yaml
yaml.safe_dump(plan, open(case / 'plan.yaml', 'w'))
roll = out / 'rollout'
# A solve can come out unsound by chance: NeDO is not repeatable, and the same cloak over the same walk covered the face in one solve of
# two and not the other (10 Dec; its run in 6 of 8). An unsound solve leaves no cloth behind and is solved again, up to `tries` in all (1-5);
# only then does the clip fail, and Garment records it with Chaos.
# The tries share the host's time cap (GraphCodeGarmentNeDO.cpp: 600 s and 2 s a frame, for the runner and every try it starts), so a
# try is started only when the ones before it say it can end in time.
try: TRIED = json.loads(os.environ.get('GC_NEDO_TRIED', '[]')) if a.attempt > 1 else []
except ValueError: TRIED = []
T0 = float(os.environ.get('GC_NEDO_T0', time.time())) if a.attempt > 1 else time.time()
TRIES = max(1, min(int(s['tries']), 5)); BUDGET = 600.0 + 2.0 * Fc   # keep BUDGET equal to the host's cap
report['attempt'] = a.attempt
if TRIED: report['tried'] = TRIED
def unsound(why):
    if KEEP_ALL: np.save(out / f'unsound_{a.attempt}.npy', pos[:, BACK])   # the refused cloth, in the bake's point order
    for n in ('positions.npy', 'settled.npy'): (out / n).unlink(missing_ok=True)
    if not KEEP_ALL: shutil.rmtree(roll, ignore_errors=True)
    took = time.time() - T0; report['total_seconds'] = round(took, 1)
    more = a.attempt < TRIES and took + 1.25 * took / a.attempt < BUDGET
    report.update(error=why); json.dump(report, open(out / 'report.json', 'w'), indent=1)   # said before another try, in case it never ends
    if more:
        print(f'NeDO solve {a.attempt} of {TRIES} unsound ({why}): solving again', flush=True)
        for n in ('P', 'pos', 'ro', 'st'): globals().pop(n, None)
        env = dict(os.environ, GC_NEDO_TRIED=json.dumps(TRIED + [why]), GC_NEDO_T0=str(T0))
        argv = [x for x in sys.argv[1:]]; k = argv.index('--attempt') if '--attempt' in argv else -1
        if k >= 0: del argv[k:k + 2]
        sys.exit(subprocess.run([sys.executable] + (['-I'] if sys.flags.isolated else []) + [str(Path(__file__).resolve())] + argv
                                + ['--attempt', str(a.attempt + 1)], env=env).returncode)
    finish(1, error=why + (f' (solved {a.attempt} times)' if a.attempt > 1 else '') + ('' if a.attempt >= TRIES else ' (no time to solve again)'))
if roll.exists(): shutil.rmtree(roll)
KEEP_ALL = bool(os.environ.get('GC_NEDO_KEEP'))   # to study a solve: a refused try's cloth (unsound_<try>.npy) and NeDO's own rollout stay in --out
if KEEP_ALL and a.attempt == 1 and inp != out / 'in': shutil.copytree(inp, out / 'in', dirs_exist_ok=True)   # and the input (the bake deletes its own)
t0 = time.time()
r = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / 'nedo_infer.py'), '--config', str(case / 'plan.yaml'), '--weights', s['checkpoint'], '--output', str(roll)],
                   cwd=src, capture_output=True, text=True)
report['seconds'] = round(time.time() - t0, 1)
if r.returncode or not (roll / 'rollout.npz').exists(): finish(1, error='NeDO run failed', log=r.stderr[-2000:])
with np.load(roll / 'rollout.npz') as ro: P, T = ro['positions'], ro['times']   # closed at once: an open .npz keeps the rollout from being cleared
pick = [int(np.argmin(np.abs(T - (settle + (first + i) / fps)))) for i in range(Fc)]
pos = to_u(P[pick])
seam = np.linalg.norm(pos[-1] - pos[0], axis=1)                    # in the travelling frame: the loop's last frame against its first
report['loop']['cloth_seam_cm'] = dict(max=round(float(seam.max()), 2), p95=round(float(np.percentile(seam, 95)), 2))
if looped and float(s['loop_blend_s']) > 0:
    # Two passes still differ (a running skirt does not repeat itself in one loop: measured 10 Dec, 13.8 cm p95 after two passes). The kept
    # pass's last stretch is blended into the first pass at the same moment of the loop: the first pass's last frame IS the kept pass's
    # first, so the loop closes exactly, and both passes hold the same body pose wherever they are mixed.
    early = to_u(P[[int(np.argmin(np.abs(T - (settle + i / fps)))) for i in range(Fc)]])
    k = max(2, min(Fc - 1, int(round(float(s['loop_blend_s']) * fps))))
    u = np.clip((np.arange(Fc) - (Fc - 1 - k)) / k, 0.0, 1.0); w = (u * u * (3 - 2 * u)).astype(np.float32)[:, None, None]
    pos = (1 - w) * pos + w * early
    # Two passes that differ lie on either side of a leg here and there, and a point mixed between them lies in the leg (11 Dec, the long
    # coat's run: one solve's passes ended 68 cm apart at most, and 52 points crossed the thigh 3.6 cm deep over the blend's three middle
    # frames, a solve sound on every other frame refused). A mixed point under the collider's skin is put back out on it, half the body
    # contact off.
    _out = 0
    for f in np.where((w[:, 0, 0] > 0) & (w[:, 0, 0] < 1))[0]:
        _bm = wp.Mesh(points=wp.array(BXn[CLIP0 + f], dtype=wp.vec3), indices=wp.array(BF.reshape(-1).astype(np.int32), dtype=wp.int32), support_winding_number=True)
        _fr = np.setdiff1d(np.arange(len(R)), held); _q = wp.array(to_n(pos[f, _fr]), dtype=wp.vec3); _hit = wp.zeros(len(_fr), dtype=wp.int32)
        wp.launch(push_out, dim=len(_fr), inputs=[_bm.id, _q, 0.5 * s['body_contact_cm'] / 100.0, _hit]); _n = int(_hit.numpy().sum())
        if _n: pos[f, _fr] = to_u(_q.numpy()); _out = max(_out, _n)
    report['loop']['blend_put_out_most'] = _out
    report['loop'].update(blend_frames=k, closed_cm=round(float(np.linalg.norm(pos[-1] - pos[0], axis=1).max()), 3))
pos[:, :, :2] += TRAVEL[:, None]; np.save(out / 'positions.npy', pos[:, BACK]); np.save(out / 'settled.npy', pos[0, BACK])
E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
E = E[~np.isin(E, held).all(1)]   # an edge between two held points stretches with the body's skin, not the cloth (cloak: 17.9x at the shoulders)
L0 = np.linalg.norm(R[E[:, 0]] - R[E[:, 1]], axis=1)
st = np.linalg.norm(pos[:, E[:, 0]] - pos[:, E[:, 1]], axis=2) / np.maximum(L0, 1e-6)
report.update(steps=int(round(T[-1] / dt)), frames=Fc, fps=fps, stretch_p99=round(float(np.percentile(st, 99)), 3), stretch_max=round(float(st.max()), 3))
if report['stretch_max'] > 4.0: report['warnings'].append(f'an edge stretched {report["stretch_max"]}x: check held points and the body')
# A cloth that came apart is no recording: 1 % of its edges past 3x. Garment records it with Chaos instead, and nothing is kept
# (10 Dec: the core cloak's walk blew up to p99 1,399x and the bake fitted bones to it, 418 cm off). A sound solve reads p99 1.1-1.3;
# a cloak whose arms swing under it 1.7, which is a look to judge, not a failure (at 1.5 it went to Chaos, which ran past the bake's time).
if not np.isfinite(report['stretch_p99']) or report['stretch_p99'] > 3.0:
    unsound(f'the cloth came apart (edge stretch p99 {report["stretch_p99"]}x, max {report["stretch_max"]}x)')
# Cloth thrown over the face is no recording either (10 Dec: a sprinting arm under the core cloak's open front threw it up to the face in
# 6 of 8 solves of the same input; the stretch above did not see it, p99 1.07 with the face covered in 64 frames). Measured on the body,
# in proportion to it, from its laid pose: its head and jaw are what rise above 87 % of its height, and the way it faces each frame is
# from its ankles to its toe tips (the points under 3 % of its height). Cloth that is not held and rested below 75 % of the height (so
# a hood or a high collar never counts) fails the solve when at least 8 of its points, and 0.5 % of them, are within 6 % of the height
# of a head point, above the frame's lowest head point and in front of the head's centre, for 0.1 s running: a brief flick is a look,
# a held cover is a failure, and cloth streaming behind the head is not counted. Frames whose head is under 55 % of the height above
# the body's lowest point (a deep bow, lying down) are not judged, and a body with no upright head on its laid pose is not checked.
# Known limit: a veil or a hood that rests low, or a scarf's tail blown into the face, counts as cloth over the face.
from scipy.spatial import cKDTree
BL = b['laid'].astype(np.float32) if 'laid' in b else BX[0]
z0, H = float(BL[:, 2].min()), float(np.ptp(BL[:, 2]))
HEAD = np.where(BL[:, 2] > z0 + 0.87 * H)[0]
SOLE = np.where(BL[:, 2] < z0 + 0.03 * H)[0]; ANKLE = np.where((BL[:, 2] > z0 + 0.04 * H) & (BL[:, 2] < z0 + 0.06 * H))[0]
free = np.ones(len(R), bool); free[held] = False
LOW = np.where(free & (R[:, 2] < z0 + 0.75 * H))[0]
upright = (H > 0 and len(HEAD) and len(SOLE) and len(ANKLE) and float(np.ptp(BL[HEAD, :2], axis=0).max()) <= 0.25 * H
           and H >= 0.8 * float(np.ptp(BL[:, :2], axis=0).max())
           and np.linalg.norm(BL[SOLE, :2].mean(0) - BL[ANKLE, :2].mean(0)) > 0.02 * H)
if not upright: report['warnings'].append('the over-the-face check was skipped: the laid body has no upright head over its feet')
elif len(LOW):
    need = max(8.0, 0.005 * len(LOW)); over = np.zeros(Fc, np.int64); judged = np.zeros(Fc, bool)
    for f in range(Fc):
        B = BX[f].copy(); B[:, :2] += TRAVEL[f]; hv = B[HEAD]; c = hv.mean(0)
        if c[2] - B[:, 2].min() < 0.55 * H: continue
        way = B[SOLE, :2].mean(0) - B[ANKLE, :2].mean(0); way /= max(float(np.linalg.norm(way)), 1e-6)
        q = pos[f, LOW]; d, _ = cKDTree(hv).query(q, distance_upper_bound=0.06 * H)
        judged[f] = True; over[f] = int((np.isfinite(d) & (q[:, 2] > hv[:, 2].min()) & ((q[:, :2] - c[:2]) @ way > 0)).sum())
    # 0.1 s (10 Dec, lane anim): a cloak's front over the mouth and nose for 4 frames (0.13 s, 3.1 % of the cloth) is plainly seen at 30
    # fps and passed at 0.2 s. A flick a person called clean read 3 % for 3 frames, so this also re-solves that one: a retry costs a
    # solve, a kept face-cover costs the clip (a blind critic preferred the Chaos record to it).
    held_frames = max(2, int(np.ceil(0.1 * fps - 1e-6))); run = longest = 0
    for f in range(Fc):
        if judged[f]: run = run + 1 if over[f] >= need else 0   # a frame not judged neither breaks nor extends a run
        longest = max(longest, run)
    report['over_face'] = dict(low_points=int(len(LOW)), head_points=int(len(HEAD)), need=int(np.ceil(need)), most=int(over.max()),
                               frames=int((over >= need).sum()), judged=int(judged.sum()), longest_s=round(longest / fps, 2))
    if longest >= held_frames:
        unsound(f'the cloth was thrown over the face ({report["over_face"]["most"]} of its {len(LOW)} points that hang below the shoulders '
                f'in front of the head at most, and held there {report["over_face"]["longest_s"]} s running)')
# Cloth held inside the body is no recording either: NeDO's contact can lose a fast limb, and the cloth then rides inside it until it
# comes free (10 Dec, skirt run at 1.5 cm sheet: 2 solves of 12 held 37-77 points 0.5 cm or more inside the forward shin for 3-4 frames
# late in the stride, read as torn strips at the hem; the sound ones at most 4 points, on single frames). A finer step or a wider contact
# reach did not remove it (3 solves at 480 Hz, 5 at 2.5 cm: the same share), so it is re-solved like a face cover. Held 2 frames, so one
# frame's graze passes; a point counts when it sits 0.5 cm under the skin by the 4 nearest faces' outward normals.
# Measured in NeDO's own frame (metres, the travel out), where BF was turned outward above.
_free = np.where(free)[0]; _in = np.zeros(Fc, np.int64); _ind = np.zeros(Fc, np.int64)
def _under(Xb, q):
    Tb = Xb[BF]; nb = np.cross(Tb[:, 1] - Tb[:, 0], Tb[:, 2] - Tb[:, 0]); nb /= np.maximum(np.linalg.norm(nb, axis=1, keepdims=True), 1e-12); Cb = Tb.mean(1)
    dd, kk = cKDTree(Cb).query(q, k=4); sd = np.einsum('ijk,ijk->ij', q[:, None] - Cb[kk], nb[kk]).mean(1)
    return int(((sd < -0.005) & (dd[:, 0] < 0.04)).sum())
for f in range(Fc):
    row = 1 + (Fc - 1 if looped and f == 0 else f)                       # a loop's kept pass starts on the clip's last frame
    q = pos[f, _free].copy(); q[:, :2] -= TRAVEL[f]; q = to_n(q)
    _in[f] = _under(BXn[CLIP0 + row - 1], q); _ind[f] = _under(BXd[CLIP0 + row - 1], q)
if True:
    _need = max(8, int(np.ceil(0.002 * len(_free)))); _run = longest = 0
    for f in range(Fc):
        _run = _run + 1 if _in[f] >= _need else 0; longest = max(longest, _run)
    report['inside_body'] = dict(need=_need, most=int(_in.max()), frames=int((_in >= _need).sum()), longest_frames=int(longest),
                                 first_frame=int(_in[0]), under_drawn_skin_most=int(_ind.max()), under_drawn_skin_first=int(_ind[0]))
    if longest >= min(2, Fc):   # one frame (a settle's still body) is judged on that frame
        unsound(f'the cloth went inside the body ({int(_in.max())} of its {len(_free)} free points 0.5 cm or more under the skin at most, '
                f'held {longest} frames running)')
# A hem folded up over the cloth above it is no recording either, though it stretches nothing and covers no face (10 Dec, lane anim: a
# knee-length wool cloak laid on the build pose came out of the walk's settle with its back and side hem folded up 60-70 cm, held the
# whole clip; a blind critic scored it 4/10, against 7-8 for the same cloak hanging). Its hem (the free points lowest at rest, a tenth of
# them) is folded where a hem point lies within 3 cm of cloth that rested 15 cm or more above it and faces it (their normals at that frame
# against each other, dot < -0.5: the hem turned back). Read on every frame, a solve whose clip-median folded share passes 2 % is
# solved again: every bake a critic scored 6 or more read under 1 %, the two scored 4 read 3.0 and 14.8 %. Without the facing (11 Dec,
# lane anim) a run's skirt bunched over the raised thigh read as folded: the long coat's run, scored 7 against Chaos's 3, read 15 % and 0
# with it; a cloak run scored 7 reads 2.4 % and is still refused. Every frame since 11 Dec, not every 10th: a run's stride is about ten
# frames at 30 fps, so every reading fell on one moment of it, the kick, where the calf lifts the back hem against the thigh for 4-5
# frames (5-9 % of the hem, left leg then right), and one solve read 3.96 % so against 1.52 % on every frame. That kick sits on the
# line: like laid solves of the long coat's run read 0, 1.22, 1.22, 1.52, 1.52, 1.83, 2.13 and 3.66 % on every frame, and three
# whose skirt rode up over the back leg or was flung to the waist 7.8, 11.6 and 13.4 %. turned_back, reported beside it, is the share
# of hem points folded on more than half the frames (a hem left folded, not one a leg folds each stride): 0 on the like solves and on
# the flung one, 6.7 and 11 % on the two ridden up.
_hem = _free[R[_free, 2] <= np.quantile(R[_free, 2], 0.10)] if len(_free) >= 20 else np.zeros(0, np.int64)
def _normals(P, tris):
    n = np.zeros_like(P)
    fn = np.cross(P[tris[:, 1]] - P[tris[:, 0]], P[tris[:, 2]] - P[tris[:, 0]])
    for k in range(3): np.add.at(n, tris[:, k], fn)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
if len(_hem):
    _folded = np.zeros((Fc, len(_hem)), bool)
    for f in range(Fc):
        _tree = cKDTree(pos[f]); _near = _tree.query_ball_point(pos[f, _hem], r=3.0); _nf = _normals(pos[f], F)
        _folded[f] = [any(R[j, 2] >= R[h, 2] + 15.0 and float(_nf[h] @ _nf[j]) < -0.5 for j in js) for h, js in zip(_hem, _near)]
    _share = _folded.mean(1); _fold = float(np.median(_share))
    report['hem_folded'] = dict(hem_points=int(len(_hem)), share_median=round(_fold, 4), share_max=round(float(_share.max()), 4),
                                turned_back=round(float((_folded.mean(0) > 0.5).mean()), 4), frames=Fc)
    if _fold > 0.02:
        unsound(f'the hem folded up over the cloth above it ({100 * _fold:.0f} % of its {len(_hem)} lowest points lie on cloth that rested '
                f'15 cm or more higher and faces them, over half the clip)')
report['cached'] = False
report['total_seconds'] = round(time.time() - T0, 1)
hit.mkdir(parents=True, exist_ok=True)
(out / 'start.npy').unlink(missing_ok=True)
if START is not None: np.save(out / 'start.npy', START[BACK])               # where the cloth started: small, kept to study a solve again
for n in ('positions.npy', 'settled.npy', 'start.npy'):
    if (out / n).exists(): shutil.copyfile(out / n, hit / n)
json.dump(report, open(hit / 'report.json', 'w'), indent=1)
if not KEEP_ALL: shutil.rmtree(roll, ignore_errors=True)   # the raw rollout at NeDO's step: positions.npy carries what Garment reads
finish(0)
