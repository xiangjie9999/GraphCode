# NeDO: Garment's baking cloth solver

Garment bakes cloth (`[bake]`, a build-time settle) with NVIDIA's NeDO, a learned cloth solver, when the machine has an
NVIDIA GPU and NeDO's Python packages; otherwise with Chaos. Players never need NeDO: the bake ships as bones.

- `vendor/nedo/` - NeDO itself (Apache-2.0, `LICENSE.NeDO.txt` at the plugin root): inference code and weights, ~0.8 MB.
- `install-nedo.ps1` - installs the Python packages, once, on demand (~5 GB, pinned): Python 3.12+, then
  `.\install-nedo.ps1`. Writes `%LOCALAPPDATA%\GraphCode\NeDO\nedo.json`. Exit 2 means no NVIDIA GPU: Chaos stays.
- `nedo_run.py` - one clip: the simulation sheet and the body every frame in, the cloth every frame out (contract in its
  header). Exit 0 done, 2 NeDO cannot run here, 1 failed; Garment falls back to Chaos on 1 and 2.
- `nedo_infer.py` - NeDO's own entry with optional deterministic modes (off by default).

Settings: `settings.json` beside the inputs. `{"fabric": {"weight": 400, "stretch": [2.96, 4.68], "stiffness": [2.66, 2.20],
"friction": 0.6, "thickness": 1.5}}` - `fabric()`'s own numbers - infers every NeDO setting (`report.json` lists them, with
notes); any NeDO key given beside `fabric` (`tri_ke`, `edge_ke`, `iterations`, `damping_rate`, ...) is declared and wins.

How a clip is solved (each a setting, its default first):
- `travel=0` - the body's travel over the ground (a clip with root motion) is taken out before the solve and put back after,
  so the cloth is solved in the frame that travels with the body; 1 lets the cloth feel all of it, as wind.
- `body_contact_cm=1.5` - the cloth keeps 1.5 cm off the body at least (more for a thick fabric), the room the bake's bone
  fit needs: at NeDO's own 0.5 cm the fitted skirt went 4.4 cm into the legs on the run.
- `loop=auto` - a clip whose last frame is its first is played twice, the second pass kept, and its last `loop_blend_s=0.4`
  blended into the first pass at the same moment of the loop, so the loop closes exactly.
- `cloth_contact_cm` - the cloth keeps off itself by one hinge spacing of its sheet (inferred, ~1.9 cm on the core skirt; NeDO's own
  2 mm let a running skirt pass through itself and stay tangled), and `query_cm` looks 2.5 times as far.
- bending: `fabric()`'s bending length, raised to the sheet's floor (3 hinge spacings) when shorter, since a sheet draws no fold
  narrower and wrinkles at its triangles instead; the report's notes say when it was raised.
- `settle_s` - the body moves from its laid pose to the clip's first over 40 % of it, then holds while the cloth settles.
  (`garment_start.npy`, optional, starts the cloth elsewhere; the sheet's own skin at the first frame was measured worse: torn
  up to 5.4x and through itself before the first step.)
- Garment's bake passes `iterations` by `[quality=]`: 10 low, 20 medium, 30 high (a fabric stiffer than NeDO was trained on
  takes 30 whatever the quality).

Kept results: NeDO runs are not bitwise repeatable, so every result is kept under
`%LOCALAPPDATA%\GraphCode\NeDO\cache\<digest>` (inputs, settings, runner and weights). The same bake returns the same cloth
in ~4 s (`report.json` `cached: true`); `--fresh` runs again and replaces it.
