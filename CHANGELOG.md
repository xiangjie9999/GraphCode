# Changelog

Each release is published on the [Releases](https://github.com/xiangjie9999/GraphCode/releases) page with its
signed manifest, signature and archive. The editor offers new releases itself. Longer notes with pictures:
[graphcode.dev/whats-new](https://graphcode.dev/whats-new). All releases are for Unreal Engine 5.7.4, Win64.

## 0.1.20 (17 December 2026)

- **Guides, which route for which job:** GRAPHCODE.md opens with a table. Meshes and small scenes come from Blender through Integrate; World is for places on real ground; gameplay is tested with `gc_play`; human motion starts from a Kimodo prompt clip on a `.gcrig` (blades and animals are hand-posed in `.gcmove`); close-up characters are MetaHuman + Garment + Groom, distant ones a 3D generator such as Meshy. SETUP.md is shorter (its history is in Docs/SETUP-REVISIONS.md) and the garment guide splits into fit, armour and skirt guides.
- **Play checkpoints:** a checkpoint restores a single-player game's player, loads around what it cannot restore and says what it skipped. A capture carries running timers and inject re-arms them; arrays, sets, maps and names load. `select:"spawned"` takes every actor the game made, `query` reads a dotted path, `stop` can wait until the game ends, and a game test no longer waits 2 s per call.
- **Navigation:** a `.gcw` payload of only `build nav` rebuilds the level's navigation and touches nothing else; `gcw_ask nav_blockers` lists what Recast takes at a point.
- **Garment `[bake]`:** records cloth with NVIDIA NeDO when it is installed and Chaos otherwise, and says which. It fits baked cloth onto bones (`bones(influences=, chains=)`) in under 3 minutes; a looping clip comes back to its first frame; a sleeve stays on the arm; `settle()` can hang in NeDO.
- **Garment making:** a pocket flap lies flat with its own edge row, a notch's rims meet mitred, a knot's tails settle on their own side, a coat's half-belt is one strap.
- **Move:** a take plays part by part (`seconds=`) and turns to face at a moment (`aim(root) [key=]`); a `clip(source=)` authored on another mesh plays as the engine plays it; a build restarts the generator when it has ended.
- **Fixes:** an effects preview no longer crashes UE 5.9 when it closes; a snapshot keeps a text field's words, not its quotes.

Archive SHA-256: `2f8c875d52475837377991df583db05c4759eb28d7d91242bc876ff68c13ce55` (146,816,612 bytes),
signed by `release-backup-1`.

## 0.1.19 (8 December 2026)

- **Motion from a video:** `clip(video='Captures/Jab.mp4', start=1.2s, frames=55)` turns a short film of one person into a clip on your character, cleaned up in the clip's body. The guide covers setup and clean-up.
- **Move, video takes:** `[loop]` returns a take to its first frame; `[stance=$Pose]` ends every take on one shared stance, stepping a planted foot that differs. A take whose root moves under its hips no longer drags its planted feet.
- **Move, collision on takes:** `collision(self, hull=(Face, head))`, `digits=skipped|checked`, `pairs=`; a short punch fits in under a minute.
- **Generated and filmed takes on a MetaHuman:** the back and neck follow the take, elbows bend on the rig's hinge, collarbones stay in their stops.
- **Face:** the eyes aim at a target; expressions layer over lip-synced speech.
- **Render:** `gc_render` films a whole clip as one MP4: up to 600 frames, 2048x2048 a frame.
- **Market:** licence holders upload packs and report a pack from the editor.
- **Baked cloth:** `[bake]` simulates a long or swinging garment once per clip and plays it back as a Geometry Cache.
- **Garment `bones()`:** openings stay open; legs pass through a swinging skirt a third less; settings survive a save. Rebuild `bones()` garments after updating.
- **Cloth fit:** smoother weights on the MetaHuman tee and sweater; the tank top and sweater ramp smoothly to the chest; a hand-drawn coat front stays put.
- **Cloth mesh:** a flared skirt draws a fifth of the points at LOD0 and looks the same.
- **Stitching:** rows sew on a turned-under rim; slanted flaps take `stitch(needles=2)`.
- **Fixes:** rare crashes in the armhole level-of-detail simplify; undeclared seam joins keep their points; `TShirtOversizedArmsDown` builds.

## Known limits

- An idle in the stance is its own `[loop]` clip; `[loop]` and `[stance=]` are not combined.
- A long or flared skirt belongs on `[as=cloth]` or a baked clip.
- A skirt's LOD1 and LOD2 can show seams in its texture.

Archive SHA-256: `e20d57d1a0877810a23d2017145d6415c05a34d11d0dface7611dd7bedbc4774` (144,714,632 bytes),
signed by `release-backup-1`.

## 0.1.18 (6 December 2026)

- **Wear a ready-made clothing mesh:** `mesh=(<asset>, $Collar, $HemLoop)` fits a clothing mesh made elsewhere onto a body, ring to ring, keeping its triangles, UVs and materials; sleeves, legs and middle rings each match their own section. `loose=` runs from 0% (resting on the body) to 100% (the mesh's own shape). Guide: `GARMENT-IMPORTED-MESH.md`.
- **Motion from words:** in a `gcmove 2` file, `clip(prompt='...', frames=, seed=)` asks a motion generator you install (Kimodo first) for the body's motion; `keys=` holds your poses, the take is kept and reused, and a held thing is made exact on top. GraphCode ships no generator or model. Guides: `GENERATED-MOTION.md`, `GENERATED-MOTION-SETUP.md`.
- **Move:** a key whose own aim or reach is not met says NOT AS DECLARED with the line and how far, and a key that starts inside the body says NOT CLEAR, instead of "clear". An unchanged move file returns its last result without rebuilding.
- **Shape reads a posed body:** `mesh(<skeletal mesh>, pose=<anim clip>)`.
- **Flipbooks from Niagara:** `gc_render` with `sheet:true` and a transparent background bakes a flipbook atlas and warns about cut, empty or clipped frames; films release memory between calls.
- **Market:** your profile, numbers on each card, and Like and Dislike on installed packs (`me`, `profile`, `vote`).
- **Unreal Engine 5.9:** built for UE 5.9 (Preview 2) beside 5.7 and 5.8.
- **Cloth:** a hang that cannot rest is refused by name instead of freezing the editor; spacing follows the fabric in `gcgarment 2`; box pockets (`gusset=`) and flaps; layers rest a clearance apart; knife pleats keep their fold; topstitch follows a guided hem; drawn creases survive settling; the weave runs straight across continuation rings.
- **Part slots:** a slot naming a shipped material (`M_SatinBrass`) builds it on first use.
- **Cloth assets as text:** a built Chaos cloth asset reads back as `kind:cloth_asset`.

Archive SHA-256: `ec5b123ab95e0532f24ec06565d477dc35ff615c46772f1cb4f95c96fd8ee767` (144,167,904 bytes),
signed by `release-backup-1`.

## 0.1.17 (1 December 2026)

- **Garment straps:** `extend($Edge@u, to=$Edge@v, width=0.4cm)` grows a strap between two edge places over the shoulder, each end tucked behind its edge; `rim($Strap, ...)` finishes it.
- **A waist that hugs the body:** `expand(0.4cm, follow)` follows the body's hollows; the note gives each opening's largest gap to the skin.
- **Cloth that looks like cloth:** woven fabrics show weft colour and a matte, thread-scale roughness.
- **`bones()` in a garment:** a skinned skirt, coat tails or cape gets its own swinging bone chains, derived from the garment and fabric.
- **Skinned clothing holds at the seams:** weights blend across underarm and shoulder seams by default.
- **Cloth drapes by its fabric on every body.** Rebuild any cloth garment you built on a plain body before this release.
- **Cloth held where you say, released gradually:** more `hang(at=..., release=8cm)` lines hold other places and fade to free; `drift=($Hips=1cm, $Hem=40cm)` sets how far the cloth moves at each ring.
- **Unreal's Chaos cloth settings in the garment:** `chaos=(Key=value, ...)` on `hang()`; unknown keys, wrong values and duplicates are refused by name.
- **Copied rings keep their ease**, then add their own `expand`.
- **Drawn cloth stays on the simulated cloth:** points bound past their triangle are re-bound, removing the long spikes on skirts and linings in motion.
- **Example:** a three-layer flared skirt.
- **Move:** feet that turn on the ball, layered performance authoring, `everyday=` ranges, declared legs in balance, motion pages and films in the render tool.
- **Docs:** guides open with a first example, steps and a "looks wrong, change this" table; `match()` fullness documented; Move guides teach bold motion by default.

Archive SHA-256: `3958aeb14fff6e59c1296fb14249a023e6909ae610370074adc0d2b91c21c35a` (131,597,128 bytes),
signed by `release-backup-1`.

## 0.1.16 (26 November 2026)

- **Move: strikes that hold and travel straight.** `stops=($Reach=0.2)` holds a pose for a stated time, also with one effort (`[effort=80%, stops=($Reach=0.2)]`). `path=(arm_r: straight)` carries the fist on a straight line instead of the shoulder's arc. `stagger=` can name the pose it leads into (`into=$Pose`).
- **Move: steadier in-betweens.** A planted leg's shape is chosen in every frame of a stance, so the one-frame knee or foot snap is gone. Between poses the elbow's side is walked instead of jumping, so the arm no longer makes a late half-turn. When every stretch of a stage declares `seconds=`, each key lands on its declared second. A rig joint can declare no acceleration of its own (`accel=none`, `twist_accel=none` in a `.gcrig`). A clip built again with this version may differ a little in its in-between frames and timing.
- **Move: trailing cuts.** A `path=trailing` cut whose walk strays up to 30 degrees past a joint's range now builds, each joint put back and named, where it used to refuse (`gc.Move.TrailingLeastPastMax 0` brings the refusal back). Two authoring mistakes are refused by name again instead of building an empty result: a point measured on a whole cycle, and a point that moves under 0.01 cm over the travel.
- **gc_render.** The `ghosts` highlight draws the whole dressed figure as translucent shapes, blue before the chosen moment and orange after. On a skeletal figure, azimuth 0 and the named views (front, rear, left, right) are the figure's own front; add `basis` set to `world` for the previous meaning. With `rig:`, the bones legend reads in that rig's own words.
- **Experimental, off by default:** per-stretch timing (`gc.Move.StretchScale 1`).
- **Known:** a motion that crosses a joint's limit between two frames can take minutes to build while it retries at higher frame rates. This is also true of 0.1.15; a fix is in work.

Archive SHA-256: `e2e25d0e04d013c96d4a1d8878be1001fab7722ae2044ffc7aea2a2a9c22f0b1` (131,001,716 bytes),
signed by `release-backup-1`.

## 0.1.15 (25 November 2026)

- **Unreal Engine 5.8 support.** GraphCode now ships one download per engine: pick the package for Unreal 5.7 or Unreal 5.8. The in-editor updater offers each editor the build for its own engine.
- **21-day trial** of all ten products (was 14 days), still started with just your email.
- **Works offline after activation.** Activate once online; after that a licence keeps working without a connection.
- **Move:** an `[over]` modifier for layering a part over a motion; a limb that starts inside the body is turned out on the first frame (with a warning, never a refusal); optional own-face collision (`gc.Move.FaceCollision`).
- **Market:** showcase photos get their own slides in the Market tab.
- **Privacy:** every GraphCode request now identifies itself only as `GraphCode`; the project name, engine build and OS are no longer sent.
- **Docs:** a new "what GraphCode can and can't do" page with a workaround for each limit (organic shapes: generate the mesh with an AI model, then clean, rig and animate it in GraphCode), a refreshed setup guide and one organised guide index.
- **Contact:** admin@graphcode.dev.

Archive SHA-256: `b866e51ce6973d93b0a1fba87bb2075dca3ed62b41df709898ffd928997f259c` (132,140,192 bytes),
signed by `release-backup-1`.

## 0.1.14 (23 November 2026)

- **Move:** hold a sword or any handle firmly from three posed values (new guide HOLDING-A-SWORD and a SwordGrip example); faster balance builds and quicker collision checks; the motion-from-video tools now ship inside Move.
- **Shape:** new presets for animals (cats, dogs, heads, paws, eyes, noses) and nature (vegetation, understory, dead wood, rocks and cliffs, stone, concrete), plus rope and weather.
- **Market:** "Get in Unreal" on a pack's web page opens it straight in your editor.
- **Garment** and **MCP** updates.
- Carries our new hardware release key, `release-tpm-2`, so later releases can be signed with it.

Archive SHA-256: `88529c88e3ba4e17b9c6ac330d262e5a2f7350d4cedcaccab71754335ae29485` (131,838,784 bytes),
signed by `release-backup-1`.

## 0.1.13 (20 November 2026)

- **Garment:** collar and cuff bands wind cleanly; cut edges lie flat at the lay; new `hang()` solver words and
  `hang(spacing=)`; `extend(..., over)` lays a strip over a cut; `band(..., ends=)`; `settle() { guide($Hem,
  $HemUp) }` lifts a hem while it hangs; curtains (track, hooks, heading fullness, hang, slide, settle, a
  pressed crease); faster garment builds; new guide GARMENT-HANG-AND-CURTAINS.
- **Move, Shape and Core** updates.
- Shape presets now come from the Market; built preset meshes are no longer bundled, so the download is smaller.

Archive SHA-256: `213830bee5c08de3214113aca55642385c848e95f7adf9a2168c2596045f0076` (130,544,448 bytes),
signed by `release-backup-1`.

## 0.1.9 (17 November 2026)

- **Garment:** live-cloth (`[as=cloth]`) builds report every solver value written, layer pairs that sit too
  close to collide, which material slots keep an earlier material, and the exact command when the stitch
  material needs creating.

## 0.1.8 (16 November 2026)

- **Garment:** sewn-on pieces (pockets, belt loops), declared edge kinds, rounded turned corners and hem layer
  zones, pressed seams with their ridge, coat lapel and zip and hoodie fixes; a new garment guide and 20
  example garments.

## 0.1.7 (12 November 2026)

- **Hair cards:** a cleaner anime look by default: one soft, broken highlight ring across the locks, and
  outlines at the rim and around big masses. Existing toon materials rebuild from the new recipes on the next build.

## 0.1.6 (12 November 2026)

- **Move:** strikes by intent (a pose's travel names its point, when it is fastest and whether the limb is
  extended; `pace=`), relaxed parts that sway, whole-body human walk steps, door and kick work, cancelling a long build.
- **Garment:** sewn by the hang, physical folds, the common game garments, skinned accessories, a hooded cloak.
- **Groom:** anime hair cards with painted tiles, bands, clumps, combing and solvers.
- **Shape:** organic patches, lofts, outlines and SVG.
- **Rig and morph:** ragdoll limits saved to the asset, morph targets.
- **Effects:** the stacked-timed-layers method for spells and fire.

## 0.1.5 (2 November 2026)

- **Garment:** the common garments (T-shirt, jeans, hoodie, joggers, zip jacket, button shirt, cargo trousers,
  tactical vest, long coat, tank top, gambeson, leather armour, linen tunic, robe, dress) built from cited
  patterns, a measured body and measured fabrics; hangs two to four times faster; mirror-symmetric trousers;
  folded collars and lapels, stitches across pieces, part seating.

## 0.1.1 (20 October 2026)

- The first signed GraphCode release: all ten products ship together.
