# Author and fit a Garment

*A GraphCode guide. Read it when clothing is the current task; [`SETUP.md`](../../SETUP.md)
routes here.*

GraphCode Garment makes clothing and armour fitted to a named body from a text recipe, a
`.gcgarment` file. The build turns the recipe into a static mesh, a skinned mesh on the body's
skeleton, simulated cloth or a MetaHuman outfit. Use it when you need to revise the clothing (a
longer sleeve, another neckline, a wider hem). For a fixed design you already have as a mesh (a
bought tee, a glove), wear it instead: `mesh=` on a `garment()` fits it onto the body and keeps its own
triangles, UVs and materials ([GARMENT-IMPORTED-MESH.md](GARMENT-IMPORTED-MESH.md)). The recipe is the source;
the built mesh is a result to inspect.

This guide gives decisions and workflow, not the grammar. Ask the tools for the grammar:
`gc_describe kind:"garment"`, then `gc_apply` and `gc_render` with `{ "help": true }`. If this guide
and the help disagree, the help is right.

## Your first garment

A jersey tank top for the shipped test body. Build the body first: apply
`Docs/Examples/GarmentBodies/TPoseBody.gcshape`, which makes
`/Game/GraphCodeExamples/Garment/SM_TPoseBody`. Every ring point below is measured on that body; on
another body, re-measure them ([step 3](#3-inspect-and-measure-the-real-body)).

```gcgarment
gcgarment 1  mesh:/Game/GraphCodeExamples/Garment/SM_TPoseBody  into:/Game/GraphCodeExamples/Garment/TankTop/Built

build {
  SM_TankTop = $Tank
  T_TankStitches = bake(decal, resolution=2048)
}

Jersey = fabric(weight=144.9, thickness=0.68mm, stretch=(20.75%, 20.75%), shear=20.30, stiffness=(1.16, 1.04), friction=1.92, knit=jersey, gauge=(15, 19.4), colour=#8C8C8C)

Neck = ring((0.000, 11.544, 137.410), (1.200, 11.470, 137.487), (2.225, 11.276, 138.022), (3.469, 10.711, 139.476), (5.324, 9.105, 142.308), (8.182, 0.000, 146.977), (6.145, -6.463, 145.267), (3.417, -8.066, 144.390), (1.026, -8.568, 144.066), (0.000, -8.645, 144.020), (-1.026, -8.568, 144.066), (-3.417, -8.066, 144.390), (-6.145, -6.463, 145.267), (-8.182, 0.000, 146.977), (-5.324, 9.105, 142.308), (-3.469, 10.711, 139.476), (-2.225, 11.276, 138.022), (-1.200, 11.470, 137.487)) {
  expand(0.274)
}
Chest = ring((0.000, 12.968, 125.120), (16.596, 1.400, 125.120), (0.000, -10.456, 125.120), (-16.596, 1.400, 125.120)) {
  expand((0.42, 0.43))
}
Hips = ring((0.000, 10.000, 98.000), (15.350, -0.500, 98.000), (0.000, -11.000, 98.000), (-15.350, -0.500, 98.000)) {
  expand(0.34)
}
Hem = ring((0.000, 10.143, 93.000), (16.668, -0.900, 93.000), (0.000, -11.857, 93.000), (-16.668, -0.900, 93.000)) {
  expand(0.274)
}
Armhole_L = ring((11.458, 0.000, 144.985), (9.179, 9.556, 138.793), (10.695, 10.201, 133.392), (14.281, 7.998, 129.572), (16.052, 5.071, 128.502), (16.849, 1.400, 128.123), (16.055, -2.222, 128.502), (14.281, -5.042, 129.572), (10.695, -8.126, 133.392), (9.179, -8.954, 138.793)) {
  expand(0.46)
}
Armhole_R = ring((-11.458, 0.000, 144.985), (-9.179, 9.556, 138.793), (-10.695, 10.201, 133.392), (-14.281, 7.998, 129.572), (-16.052, 5.071, 128.502), (-16.849, 1.400, 128.123), (-16.055, -2.222, 128.502), (-14.281, -5.042, 129.572), (-10.695, -8.126, 133.392), (-9.179, -8.954, 138.793)) {
  expand(0.46)
}

Tank = garment($Neck, $Chest, $Hips, $Hem, loose@1=0%, loose@2=100%, loose@3=0%, fabric=$Jersey) {
  cut($Armhole_L)
  cut($Armhole_R)
  construct(edge=turned(1.9cm))
  relax(1)
  rim($Neck, turned(1.5cm, twice))
  rim($Armhole_L, turned(1.5cm, twice))
  rim($Armhole_R, turned(1.5cm, twice))
  stitch($Hem, offset=1cm)
  stitch($Neck, offset=1.5cm)
}
```

How it reads: a **ring** is a closed loop of points typed on the body's skin (`expand` stands it off
the skin); a **garment** is cloth laid between its rings, `loose@n` saying how closely it follows the
body at ring `n` (0% on the body, 100% spanning ring to ring); `cut` opens the armholes;
`construct` lays the cloth; `rim` turns an edge; `stitch` draws a seam's stitch row; `fabric` says
what the cloth is; `build` names what to make (stitch rows need a `bake(decal, ...)` line there to be
drawn).

1. **Write** the file. A `.gcgarment` is a whole program with no signature: apply it whole.
2. **Build** it: `unreal_gc_apply create:true`, the body file first, then the garment. Read every note
   the build prints.
3. **See** it: `unreal_gc_render`, lit, from the front, back, both sides and at a grazing angle.
4. **Change one thing** (move the `Hem` ring down, raise `loose@2`, edit a fabric number), rebuild,
   render again.

## Where the detail lives

This guide is the entry guide. Sewn-on pieces, edge finishes, straps and press direction are in
[GARMENT-PIECES-AND-EDGES.md](GARMENT-PIECES-AND-EDGES.md). The game cloth's solver words on
`hang()`, a hem held up while the garment hangs, and curtains are in
[GARMENT-HANG-AND-CURTAINS.md](GARMENT-HANG-AND-CURTAINS.md). A ready-made clothing mesh worn by a body
(`mesh=`, sleeves by their own pair, `loose=`) is [GARMENT-IMPORTED-MESH.md](GARMENT-IMPORTED-MESH.md). Armour is [below](#armour-is-a-garment).
A wrap skirt, band, ties and hem are under [A skirt: wrap, band, ties, hem](#a-skirt-wrap-band-ties-hem).
Simulated cloth, skinned weights, a garment's own swinging bones and walking in a skinned garment are
under [Fit, skinning and collision](#fit-skinning-and-collision-are-different-claims). How a fabric
looks is under [Make it look like cloth](#make-it-look-like-cloth).

## You want → write

Each row names the spelling in one line; the last column is where it is explained. If the installed
description (`gc_describe kind:"garment"`) and a row disagree, the description is right.

| You want | Write | Ask or read |
|---|---|---|
| cloth that looks like cloth, not glossy plastic | leave `material=` off; write `knit=` or `weave=`, `gauge=` and `colour=` on the `fabric()` line | [Make it look like cloth](#make-it-look-like-cloth) |
| a plain T-shirt, start to finish, with the file, the body and the pictures (the other common garments: hoodie, jeans, coat, jacket, trousers and more) | copy and build the shipped example | [Examples/TShirt](../Examples/TShirt/README.md); the rest in [Examples](../Examples/README.md#common-garments-worked-garment-files) |
| a pocket as its own piece of cloth | `PocketR = patch($EdgeR1, $EdgeR2, $EdgeR3, $EdgeR4, $EdgeR5, open=$EdgeR1, turn=1cm, hem=1.27cm)` after drawing its five sides as `line()`s | [pieces and edges](GARMENT-PIECES-AND-EDGES.md#a-piece-of-cloth-sewn-on-patch) |
| a belt loop or a label cut raw | `Loop1 = patch($L1Out, $L1Top, $L1In, $L1Foot, turn=0, ply)`, `layers=3` for a strip folded in three, then `stitch` rows on its sides and `tack($L1Top@0.5, length=0.95cm)` | [belt loop](GARMENT-PIECES-AND-EDGES.md#a-belt-loop-a-raw-strip-folded-to-plies) |
| clear space under a sewn-on piece | add `gap=0.1cm` to the `ply` patch | [gap](GARMENT-PIECES-AND-EDGES.md#clear-space-under-the-piece-gap) |
| a faced edge (meshed as a turned edge) | `rim($Low, faced(6cm, $Lining))` with `Lining = fabric(...)` declared | [edge kinds](GARMENT-PIECES-AND-EDGES.md#declare-the-kind-of-the-edge) |
| a hem turned twice with a narrow first turn (`first=` is read but does not change the mesh) | `rim($Low, turned(2cm, twice, first=6mm))` | [edge kinds](GARMENT-PIECES-AND-EDGES.md#declare-the-kind-of-the-edge) |
| one edge finished differently from the rest | `construct(edge=turned(2.54cm, twice))` for the garment, then `rim($Low, raw)` for that edge | [edge kinds](GARMENT-PIECES-AND-EDGES.md#declare-the-kind-of-the-edge) |
| a seam allowance pressed to one side | `press($Armhole_L, -0.635cm)` | the seam row of the table below |
| a facing that follows the topstitching | `press($FlyL, -3.195cm, follow=($J1, ..., $J7), margin=0.68cm)` | [press direction](GARMENT-PIECES-AND-EDGES.md#which-way-a-pressed-seam-stands-plain-and-follow) |
| a woven's look: denim, poplin, satin, oxford | `weave=twill(3/1, z), gauge=(26, 16)` on the `fabric()` line | [woven looks](GARMENT-PIECES-AND-EDGES.md#woven-fabric-looks) |
| a wrap skirt | the skirt cut open down a drawn line, `cut($Wrap)`; or a lap riding it, `Overlap = extend($Lap, 14)` off `Lap = line($Waist@0.06, $KneeHem@0.16)` | [a wrap skirt](#a-wrap-skirt) |
| a waistband that shows as a band | `band($Waist, width=4.13cm, fabric=$Twill, cut=100%)`; a turned `rim()` is the garment's own cloth turned inside and does not show | [a band shows](#a-band-shows-a-turned-edge-does-not) |
| a waistband that runs on into ties | a sash garment of its own, cut open, its two sides `extend`ed into ties and tied in a declared knot | [ties](#a-waistband-that-runs-on-into-ties) |
| a knot (square or half) | `Knot = constraint(at=, facing=)`, then `guide($EndA, $Knot@wrap, place)` and `guide($EndB, $Knot@wrap, place)` | [knots](#knots) |
| a curtain hung from a pole on hooks, with a pressed crease if wanted | `Pole = track((x, y, z), (x, y, z))`, `Left = panel(width=250, drop=230, fabric=$Linen) { heading(hooks, on=$Pole, every=12.5cm) settle(time=3, slide=2) }`; built as a static mesh against a room mesh | [a curtain](GARMENT-HANG-AND-CURTAINS.md#a-curtain) |
| a narrow hem turned twice | `rim($Hem, turned(0.635cm, twice))`; older spelling `rim($Hem, turned=0.635cm, layers=3)` | [narrow hem](#a-narrow-hem-and-a-top-that-narrows) |
| a skirt's top shaped in to the waist | darts: `DartFROther = cut($DartFR)`, then `sew($DartFR, $DartFROther)` | [darts](#a-narrow-hem-and-a-top-that-narrows) |
| where a simulated skirt is held | `hang(from=$Hips)`, the widest round of the seat | [where to hold the cloth](#fit-skinning-and-collision-are-different-claims) |
| a leg or sleeve cut longer than the body, stacking above the cuff that grips it | `length($Knee_R, $Ankle_R, 1.75cm)` below `construct()`, in the block whose rings it names | [cloth cut longer](#cloth-cut-longer-than-the-body-lengtha-b-cm) |
| the game cloth's solver, said in the recipe | `hang(from=$Hips, damping=5%, local_damping=30%, iterations=12, substeps=4, ccd, self=0.6cm, repair)`; `spacing=1.25cm` for finer simulated points | [solver words](GARMENT-HANG-AND-CURTAINS.md#hangs-solver-words-the-game-cloth-said-in-the-recipe) |
| a skirt or any garment fitted on a MetaHuman | `mesh:` naming the MetaHuman character asset, not its assembled body mesh | [step 3](#3-inspect-and-measure-the-real-body) |
| a ready-made clothing mesh (a bought tee, jeans, a glove) worn by the body, keeping its own triangles, UVs and materials | point at one loop on its outer surface for each body ring (three or more points each, front first), then `Tee = garment($Neck, $Hem, mesh=(/Game/Imported/SM_Tee, $Collar, $HemLoop), loose=40%)`; `loose=` is 0% (rests on the body) to 100% (matched ring to ring); each sleeve its own pair, `add($SleeveL)`; through a knee or an elbow, a middle ring and its loop (`garment($Thigh, $Knee, $Ankle, mesh=(..., $ThighLoop, $KneeLoop, $HemLoop))`) | [wear a clothing mesh](GARMENT-IMPORTED-MESH.md) |
| a tee pulled up a little, with creases: a hem lifted and held there while it hangs | `HemUp = ring((0, 10.2, 94.5), level) { expand(0.26) }`, then `settle() { guide($Hem, $HemUp) }`: the whole hem is taken to the ring and held, its spare cloth folding on its own; held all round, so it gathers into a band (a lift at a few points is not supported) | [the recipe](GARMENT-HANG-AND-CURTAINS.md#a-tee-pulled-up-a-little-with-creases) |
| a ring standing off the body, or a level ring | points typed on the skin, then `expand(1.5)` or `expand((0.93, 2.54))`; for a level ring every point at one height | [step 3](#3-inspect-and-measure-the-real-body) |
| a waist ring that follows the body's own curve, for bare skin | `Waist = ring((0, 12.8, 110.2), (-1, -4.8, 110.1)) { expand(0.4cm, follow) }` | [a waist that follows the body](#a-waist-that-follows-the-body) |
| a flared skirt in three layers sharing one waist | three `garment()`s from the same `$Waist`, each `over=` the ones beneath, `hang(from=)` on each, one `band()` | [a three-layer flared skirt](#a-three-layer-flared-skirt) |
| a simulated skirt's collision, solver and material settings | nothing to write: the build sets it | [what the asset is written with](#fit-skinning-and-collision-are-different-claims) |
| a slanted princess seam on a one-piece bodice | Below `construct()`, draw `Princess = line($Neck@0.1, $Waist@0.06)`, then `Other = cut($Princess)` and `sew($Princess, $Other)`. Both endpoints are on the bodice's own rings. Add `press($Princess, 0.8cm)` after sewing. | [Drawn cuts and seams](GARMENT-PIECES-AND-EDGES.md#drawn-cuts-and-seams) |
| a V taken out of a neckline | Draw two lines from the neckline that meet at the same interior point on a front line. Apply `cut($VRight, $VLeft)`, then finish both open edges with `rim()`. | [Drawn cuts and seams](GARMENT-PIECES-AND-EDGES.md#drawn-cuts-and-seams) |
| a panel or cape cut from a tube | `cut($L, $R, keep)` between two lines drawn ring to ring | [keep the cloth between two lines](GARMENT-PIECES-AND-EDGES.md#keep-the-cloth-between-two-lines-cuta-b-keep) |
| a thin strap, tie or loop between two places on open edges | `StrapR = extend($Top@0.372, to=$Top@0.121, width=0.4cm)` | [a strip grown between two edge places](GARMENT-PIECES-AND-EDGES.md#a-strip-grown-between-two-edge-places-straps-ties-loops) |
| parallel rows inside a pocket edge | Write `stitch($PocketTop, needles=2, gauge=6.4mm)` on the patch's own side. The second needle steps inward from the first. Use `offset=` to place the first row. | [Patch-side stitches](GARMENT-PIECES-AND-EDGES.md#a-belt-loop-a-raw-strip-folded-to-plies) |
| move a measured ring off the body | Write `move()`, `shift()` or `swing()` in the points ring. The build measures the ring through its points first, then copies it and applies the rest of the instructions to the floating copy. | `gc_describe kind:"garment", block:"ring"` |
| a skirt, coat tail or cape with its own swinging bone chains | `bones()` in the garment's body, built `[as=skeletal]` | [bones()](#a-skinned-garment-with-its-own-swinging-bones-bones) |
| a loose top or wide sleeve whose skinned weights still tear at the armpit | `skin(smooth=12, strength=50%, reach=3%, facing=any, layered)` in the garment's body | the build note "the largest weight change across one edge" |
| skinned weights kept exactly as copied from the body | `skin(blend=off)` in the garment's body | the same note |
| one line an author edits to change a length, a fullness or a fabric number | `Name = value(<number><unit>, <low>..<high>)` at the top, then `$Name` where the number goes | [named values](#named-values-the-knobs-an-author-edits) |
| see where a hung opening stands off the body | read the build's opening gap note for the rim and the first 4 cm of cloth | [then read what the build says](#3-inspect-and-measure-the-real-body) |

## Make it look like cloth

A garment with no `material=` is dressed in GraphCode's own cloth material, `/Game/GraphCode/Garment/M_GcFabric`: matte (roughness 0.8), mid
grey. The fabric line says the cloth: the build draws the knit or weave as a tiling normal map at its real size and puts it, with the
colour, on the instance each slot wears, so light breaks up on it like cloth. A woven shows both its yarns, the warp's colour and the weft's.

```gcgarment
# A single jersey, from the shipped TShirt example: 15 wales x 19.4 courses a cm.
Jersey = fabric(weight=144.9, thickness=0.68mm, stretch=(20.75%, 20.75%), shear=20.30, stiffness=(1.16, 1.04), friction=1.92, knit=jersey, gauge=(15, 19.4))
# A denim: 3/1 right-hand twill, 26 ends x 16 picks a cm, indigo warp over a natural weft.
Denim = fabric(weight=426.7, thickness=1.10mm, stretch=(3.2%, 2.3%), shear=314, stiffness=(4.02, 2.37), friction=0.53, weave=twill(3/1, z), gauge=(26, 16), yarn=(100tex, 80tex), crimp=(12%, 6%), fibre=cotton, colour=(#31343A, #EAE0CE))
```

- `knit=jersey` or `knit=rib1x1`; `weave=plain`, `twill(3/1, z)`, `satin(5, 2)`, `basket(2/2)` or `herringbone(2/2, 8, z)`. A fabric is knitted or
  woven, never both. `gauge=(wales, courses)` or `(ends, picks)` a cm is required with either, from the fabric's spec, not by eye.
  Refused by name: a `knit=` or `weave=` without `gauge=`, a `gauge=` without either, both `knit=` and `weave=`, and a knit given
  `(#warp, #weft)`, `yarn=` or `crimp=` (a knit has one yarn: `colour=#8C8C8C`).
- `colour=#RRGGBB` is a swatch's sRGB; a woven takes `(#warp, #weft)`. Without it the cloth is the grey above.
- **`material=$X` replaces M_GcFabric with your own material.** The look words are still written, onto an instance of your material, and show only
  where it reads `WeaveNormal` (the weave) and `FabricColour` (the colour); otherwise the build's note says by name that the look shows nothing there.
  The way to keep the weave under your own material is to make it an instance of M_GcFabric. A material of your own with a low roughness and
  no weave normal is what makes cloth read as glossy.
- The roughness is 0.8 and no fabric word changes it or adds a sheen: satin's narrow highlight and cotton's soft fuzz are not declarable.
- Check the weave at the distance it will be seen: a woven's relief is millimetres, so judge it under a directional light on the body, not in a thumbnail.

## Place Garment in the character pipeline

Keep each authoring concern with its real owner:

```text
character presentation
├─ person and identity ................ .gchuman, or an existing body asset
├─ garment construction ............... .gcgarment
│  ├─ rings, silhouette and openings
│  ├─ fit, looseness, clearance and thickness
│  ├─ cloth shaping and garment-to-garment composition
│  └─ generated static, skinned or outfit result
├─ rigid or modelled garment parts .... .gcshape, referenced by the garment
├─ armour ............................. .gcgarment layers + .gcshape plates and rivets together
├─ hair and brows ...................... Groom or the character's own sources
├─ body and facial motion .............. Rig and Move
└─ what a MetaHuman is wearing ......... the character asset's .gc outfit block
```

The divisions matter:

- `.gchuman` makes or identifies the person. It does not own a wardrobe design.
- `.gcgarment` makes clothing against a named body. It does not change that body.
- A character's `.gc` chooses what the character wears. It does not own the rings, cuts or folds
  that made the clothing.
- `.gcshape` owns buckles, buttons, badges, spikes, pads and other modelled parts. Garment may place
  a Shape entry and pass it values, but should not copy the part's geometry into the garment source.
- `.gcmove` owns motion. A garment must be tested against that motion, but the garment recipe does
  not own the animation.

See [the character guide](CHARACTERS.md) when clothing must work with body motion, facial animation,
hair or MetaHuman assembly. See [the content guide](CONTENT.md) when choosing between authored,
existing and imported source content.

### Garment, mesh and character are not synonyms

| Thing | Role |
|---|---|
| Body mesh | The surface and, when present, skeleton the clothing is authored against. It is an input and is not modified. |
| `.gcgarment` | The revisable construction source: body-relative rings, pieces, fit and build choices. |
| Built garment mesh | A generated Unreal result. It can be rendered and inspected, but its vertices cannot reconstruct the recipe that made them. |
| Imported clothing mesh | Existing fixed content. Importing or fitting it does not turn it into a parametric `.gcgarment` design. Keep its original source and licence. `mesh=` on a `garment()` wears one on a body ([how](GARMENT-IMPORTED-MESH.md)). |
| `.gchuman` | A person's identity and body-generation intent. It does not own the wardrobe. |
| MetaHuman character | A character asset that can wear generated wardrobe items and supply a refittable outfit body. |

Use an existing or imported clothing mesh when the fixed design is what the project wants. Use
Garment when the AI must own and revise the construction: longer sleeves, another neckline, a wider
hem or a different fit. Do not promise that GraphCode can recover those decisions from arbitrary
triangle geometry.

## Keep a clean, layered construction source

Characters and models should normally be made in parts. Preserve a clean base body and head, then
keep hair, brows, clothing and accessories as separate sources. Here, **bare** means uncluttered for
construction. It does not prescribe nudity or the final presentation.

Fit a garment against that clean body because it gives every later stage an honest reference:

- skin weights come from the body under the cloth;
- covered-body masks can be derived without another outfit already hiding the surface;
- overlap between a shirt, trousers, coat, belt and accessories can be allowed explicitly;
- collision and clearance are measured against the body rather than an unknown earlier layer;
- each layer keeps independent materials, detail levels and simulation policy;
- the layered sources survive even if a final character is baked or merged for delivery.

Do not use a previously assembled MetaHuman mesh as the only fitting source when its current outfit
has already removed covered body geometry. Use the complete construction body. The dressed character
is still essential later, but as a presentation and motion test.

Preserve all layered sources before any final bake. A merged delivery mesh cannot recover the body
surface, garment recipe, hidden-body decision or independent material and simulation boundaries that
were collapsed into it.

## Choose the result for the job

The output kind is a deformation and reuse decision, not a quality ladder.

| Result | Use it for | What it does not do |
|---|---|---|
| Static mesh | Shape, silhouette and still-pose proofs; rigid clothing or a fixed prop | Follow a skeleton or behave like fabric. |
| Skinned mesh | Clothing for the source body that should follow its skeleton | Refit itself to unrelated bodies or collide like simulated cloth. |
| MetaHuman outfit `[as=outfit]` | A wardrobe item that Epic's outfit pipeline can refit to another rigged MetaHuman | Become simulated merely because the result is a Chaos cloth asset. |
| Simulated cloth `[as=cloth]` | Clothing that drapes, swings and collides through Chaos; on a MetaHuman, a simulated wardrobe outfit | Work without a declared held region, the ChaosClothAsset plugin and the body's Physics Asset. |

A GraphCode MetaHuman outfit built `[as=outfit]` is **render-only clothing**: a skinned render mesh
plus the source body needed by Epic's refit path. It has no simulation mesh. An `[as=cloth]` build
adds a simulation mesh of the garment's middle, held where `hang(from=$Ring)` says. On a MetaHuman,
that build also goes through the wardrobe path. The engine generates the simulation pattern.

The MetaHuman build also derives the wardrobe item and covered-body maps. The character then wears
that item through its own `outfit` block. Keep that last step separate from building the garment: one
creates reusable clothing; the other chooses a character's current presentation.

## A safe authoring workflow

### 1. State the clothing job

Record the body, reference pose, clothing type, expected outer and inner layers, required openings,
camera distance and target result. Decide whether the garment is a still proof, skinned clothing for
one body, a refittable MetaHuman outfit, or simulated cloth. Do not add simulation just because the
project has Chaos.

For production work, choose one representative garment and one representative character first. A
T-shirt, skirt or pair of trousers exposes fit, openings, skinning, masks and materials more usefully
than a library of uninspected outputs.

### 2. Discover the installed surface

Read the Garment description and the apply/render help before writing. A `.gcgarment` is a whole
program, not a `.gc` projection: it has no asset signature, binary signature or coverage
declaration. Apply the whole document. Never turn a refusal into hand-written syntax.

The description covers body-derived rings and copied floating rings; profiles; multi-ring garments;
fit, clearance and thickness; cuts, additions and joins; construction and relaxing; cloth extension
and sewing; guided and tightened free cloth; optional Shape parts; and static, skinned and MetaHuman
outfit results. Ask its narrower branches for the exact form.

### 3. Inspect and measure the real body

Render the actual source body in its authoring pose. Use the render tool's supported hit-query mode
to obtain surface points for necklines, cuffs, armholes, waist, hem, face opening and other landmarks.
Write those measured points into the recipe. Example coordinates from a fixture belong to that
fixture and are not a fit for another body.

Confirm scale, axis, pose, complete body coverage and skeleton before building clothing. On a
MetaHuman, use the complete merged head/body source used for fitting, not only the visible assembled
geometry. A body with hidden torso faces may still look correct while being unusable as the skin and
collision reference.

**Fitting on a MetaHuman.** An assembled MetaHuman's body mesh has no skin under the clothes it wore
when it was assembled: the outfit's body mask takes that geometry out. A ring measured there finds
nothing, and the build refuses it as "has a point off the body" or "found no closed ring round the
body through its point". Name the MetaHuman character asset itself as `mesh:` instead, as the shipped
SkirtFabrics example does (write the path of your own character asset): it is read as its head and
body merged, at rest, detail level 0, welded, with small pieces such as eyes and teeth left out, and
the build's note says what it kept. Read the note and every ring line before trusting it; where the
skin is still missing, fit on a whole body (the source body or a clean copy) and keep the dressed
character for the presentation test. To show skin a new garment uncovers, such as legs under a
shorter skirt: the build writes the wardrobe item and its body mask; wear the item in the character's
`outfit { }` in place of what it wore and assemble again. Clothes the character already wears are not
measured against: crossings are counted on the garment's own cloth and against the body, and `over=`
names only garments of the same file.

**Check every ring before you build cloth between rings.** Most badly folded, pinched or twisted
cloth starts with a bad ring. The dry run prints one line per ring; read each one:

- **Its facing.** A ring round the torso or a leg should read `counts clockwise looking down`. One
  that reads `looking (0.48, 0.04, -0.87)` is tilted about 29°. A ring found through one or two
  points is the shortest flat cut through them, and near the armpits that cut runs over a shoulder.
  Draw a chest ring near the armpits through four points (front, side, back, side) to keep it level.
- **Its length.** Compare it with the body at that height. A chest ring 20 cm longer than expected
  has wandered over a shoulder or into an armpit.
- **`@0` on both of a garment's rings at the same place round the body.** The grammar is explicit:
  "a twist is declared by where the two first points sit, never corrected". A waist ring starting at
  the front and a chest ring starting at the side makes cloth that spirals a quarter turn.
- **Measured points, not guesses.** Take every point from the render tool's hit query on the actual
  body. A point off the skin makes a ring that is not where you think it is.

**Where a ring lies on the skin.** Every typed point is moved onto its nearest skin, and a point more
than 1 cm from the skin is refused ("has a point off the body"). No typed point floats, so never type a
stand-off: put the point on the skin and stand the ring off with `expand(cm)`, which pushes each point at least
that far off its nearest skin (a stretch that would cross a hollow is drawn straight across it instead), or `expand((up, side))`, two amounts blended round the ring (`up` toward its
`@0` and across from it, `side` square to that). A ring through three or more points is a smooth curve
through them, put onto the skin wherever the skin bulges past the curve; at the default `smooth=100%`
it bridges a hollow straight across, and below 100% it is drawn toward the skin and follows it. A ring
through one or two points is the shortest flat cut of the body through them, its hull at 100%. Turned
to the shortest cut, a two-point ring can slope with a sloping waist. For a level waist, type four
or more points at one height (front, side, back, side) and read the ring's line: the curve through
them keeps that height except where the skin bulges past it and where each point was moved onto its
nearest skin.

```gcgarment
# Five points at one height round the chest, then stood off the skin by two amounts.
# Source: Plugins/GraphCode/Docs/Examples/ButtonShirt/ButtonShirt.gcgarment, lines 15-17.
ChestOnSkin = ring((-1.592, 12.672, 123.640), (0.000, 12.746, 123.640), (16.475, 1.350, 123.640), (0.000, -10.382, 123.640), (-16.475, 1.350, 123.640)) {
  expand((0.93, 2.54))
}
```

**Then read what the build says about the cloth.** The build checks the rings of each
garment against each other and measures the cloth it lays, in a dry run too:

- A note when two rings a garment is laid between face more than 20° apart, and when their `@0`s sit
  more than 45° apart round the body. Both are either meant or the fold the build is about to make.
- Each build line ends `folds N (M through), crossings C, inward I`. `folds` counts triangles facing
  against their neighbours; `M through` are the ones that pass through the cloth, which are real folds,
  and the rest are creases. `crossings` counts triangles passing through another part of the garment:
  the cloth through itself, or a thick garment's outside wall through its inside. `inward` counts cloth
  facing the body it lies over. A note under the line says where each lies, largest cluster first.
- The "laid flat in UV0" note says how evenly the cloth is laid in its UVs, as a range of its true size.
- In a full build, `finished as hung, uncut` means finishing reused the simulation mesh.
  `finished finer` means finishing subdivided the sheet, and the note gives its before and after counts.
- The `dry-run finishing` note lists the turned rims, bands, presses and stitch sheet used by each output. It says when the full build will hang the cloth first. The blank or bare garment's note has no finishing operations to list.
- On a full build that hung the garment, each opening reports its largest gap to the skin at the edge and within the first 4 cm along the cloth. The note gives the body's XYZ and the distance along the cloth. A named body ring warns when the gap is more than 0.7 cm beyond its allowance. An opening on a floating ring gives the measurement without an ease warning. If the body mesh is open there, the note identifies missing skin. Where `over=` names underlying cloth, the build says the clearance from that cloth is unmeasured.
- **A layered hem and its seam.** The laid hem gap names the outer hem and the garment beneath it. It reports the range where a ray through the outer boundary finds the inner garment and gives the point with the largest gap. A negative measurement means the inner cloth reaches past the hem at that sample. A dry run measures this from the laid cloth. A real hang also reports the largest vertical drop below the laid first ring, where it can follow that seam's cloth through the hang.
- **The laid scale in UV0.** The build reports the laid scale of the outside cloth in UV0. When the measured range falls below 80% or exceeds 125%, the warning gives the approximate size a print, weave or stitch sheet will appear on the cloth. For a tiling design, a `uv(20cm)` chart lays one tile across every 20 cm of cloth. Check seams and tight curves in the finished mesh.

A tilted ring shows as speckle and a top rising over one shoulder: the cloth has folded, and its UVs
lay the folded piece many times too large, so a texture tiles into noise. The fold is real geometry
(`folds` and `crossings` count it); fix the ring.

Then build a static result and render it lit, from all sides and at a grazing angle, before adding
anything else. `gc_apply save:false` leaves a garment build's assets dirty in the editor rather than
saved. The exception is a line that goes into a MetaHuman's wardrobe: the wardrobe writer saves as it
writes, so that is refused by name before anything is built.

#### A waist that follows the body

A waist ring that must lie on bare skin, not stand off it by a uniform ease, follows the body's own
section: `expand(0.4cm, follow)`. Type one or two points on the waist. The build takes the one skin
section they select and offsets it by that clearance at every station, so the cloth hugs the skin
instead of bridging a hollow.

```gcgarment
Waist = ring((0, 12.8, 110.2), (-1, -4.8, 110.1)) { expand(0.4cm, follow) }
```

- Knob: one clearance of at least 0.1 cm. For a tucked-in top use a plain `expand(2)`.
- Refused by name: a ring through three or more points, a floating copy, a two-amount `expand((up, side))`, any other step on
  the ring (except a rotate), a `smooth=` above 0%, points that select more than one closed section, a
  section that doubles back round its centre, and a section that loses the skin at that clearance.
  Fix: one or two points on one section, and a smaller clearance.
- A followed ring can still be copied into an ordinary floating ring.

#### A three-layer flared skirt

Three skirts of different lengths hang from one fitted waist: a long lining, a middle layer and a
shorter outer layer that alone carries the waistband. Each layer is its own `garment()` built to its
own mesh; each shorter one is `over=` the longer ones so it clears them, each has its own `hang()`, and
the hems flare by `ring($Round) { move(...), expand(...) }` from one round hip section, the shorter
layers flaring faster.

```gcgarment
OuterLayer = garment($Waist, $OuterGuide, $ShortHem, loose=100%, fabric=$OuterSilk, over=($LongLayer, $MiddleLayer)) {
  construct()
  rim($ShortHem, turned(0.6cm, twice))
  band($Waist, width=3.2cm, fabric=$OuterSilk, cut=100%)
  hang(from=$OuterGuide)
  settle(time=3)
}
```

Build all three from `build { }` and set the file's `mesh:` to your own body; its rings are measured on
the example character. The full recipe is `Docs/Examples/ThreeLayerFlare/ThreeLayerFlare.gcgarment`.
The hang is long (about three minutes at full detail): `wait:0`, and reduce the static mesh's LOD0
with the engine's native reduction for a still display.

### 4. Build the silhouette before details

Start with the fewest rings that express the garment. Check the neckline, openings, waist, hem and
overall outline on the body. Add middle rings only where the silhouette needs another controlled
station, such as a shirt that must hang from the bust rather than follow the fold below it.

Keep these decisions separate:

- **fit**: how closely the cloth follows the body between rings;
- **clearance**: how far it stands off the body;
- **thickness**: whether the result is a sheet or a visible solid shell;
- **fullness**: how much cloth is fitted around an edge;
- **width**: the outline held by the rings themselves.

More cloth does not automatically make a wider skirt. It makes deeper or more numerous folds inside
the silhouette the rings allow. Widen the outline deliberately when the design calls for a flare.

Build and render a simple static result first. This isolates construction and surface problems from
skinning, wardrobe and animation problems.

**Shape a top from a real pattern, not by eye.** Measure the body's girths at the chest, waist,
hip line and hem height by slicing its mesh, take ease and lengths from a published pattern's own
defaults (FreeSewing's code is open), and write every number's source beside it:

- **Neckline at the base of the neck.** Through the shoulder-neck points, where the shoulder slope
  meets the neck column, and dropping to the block's back and front neckline depths below them, round
  as a drafted neckline is (a quarter ellipse each side: give it points between). A ring on the neck
  column reads as a mock neck, and cloth gathers into it. A block's front depth assumes a
  forward-leaning neck; on an upright one it drops the front to a boat neck. Measure the base of the
  neck column on the body, put the ring there, and check its length against the pattern's neck girth.
- **A chest ring at the pattern's chest ease**, as a middle ring just below the armholes (a middle
  ring may not cross a cut armhole), expanded by the ease over 2π. Without it the cloth bridges from
  neck to hem and hangs as a tent. Ramp the section above it from 0% to 100% (`loose@1=$Profile`)
  and span the section below at 100%: a jump from 0% to 100% at the ring shows as a ledge there.
  The armhole's underarm point stands straight above the chest ring's built side, as a tee's side seam
  runs down from it; a side let out past it lays the body inside the sleeve, and the build says so in a
  note ("laid through each other").
- **The hem at the pattern's length and hip ease**, with points at the front, back and both sides:
  a front-and-back ring takes the shortest path over the hips and comes out slanted.
- **A sleeve at the pattern's biceps ease**; a hem ring several centimetres off all round flares.

**How the cloth is made.** Every garment is laid out in 3D as one paper-thin sheet: `construct()`
shapes it on the body, and the pieces you write are regions of that sheet, sewn where you sew.
Thickness is a number stored on each piece and grown into a solid only at the end. The hang then
rests the cloth at that shape's own lengths, each piece laid flat (a flat piece is kept only where
it agrees with the built shape within about 3%), so it settles into the shape you built; with no
`settle()` written it hangs for 3 seconds; `settle(off)` keeps it as laid and does not hang it (no
seconds of Chaos, and its note says the cloth was not hung). A hang that comes apart - its edges more
than twice their laid length at the 99th of every 100 - is refused, never saved; a knot's settle stops
after two minutes, or when the task is cancelled, and says its 120 s budget of frames ran out. A garment cut smaller than the body (`loose=` below 0%)
is laid at its 0% shape and hung with its cloth shorter across the grain, at the knit's own
stiffness for a stretch fabric. Read the build's notes after every build.

A hang simulates cloth 2.5 cm apart, so it cannot form a fold narrower than 5 cm. When a hang
leaves cloth through cloth, its note says how many of those triangles sit in the top, middle and
bottom third of the settled garment: crossings in the top third are a crumpled seam, in the bottom
third a hem folding into itself.

#### Fuller or tighter cloth at a ring: `match($Ring, %, style)`

`match()` says how much cloth runs along a ring against the ring's own length, and how the extra
shows. Write it below `construct()`, in the garment that owns the ring.

```gcgarment
match($Waist, 180%, gather)            # 1.8 times the waist's length, gathered onto it
match($Waist, 160%, gather(every=8cm)) # gathered in folds about 8 cm apart
match($Waist, 150%, pleat(12))         # twelve pleats round the ring
match($Waist, 150%, pleat(every=4cm))  # a pleat every 4 cm
match($Hem, 130%, ease)                # a little extra, eased in with no visible folds
match($Cuff, 80%, stretch)             # less cloth than ring: a knit cuff drawn on (rib 75-90%)
match($Waist, 200%, gather, falloff=100%)  # the fullness has all gone by the far end
```

| Knob | What it does |
|---|---|
| the percentage | above 100% more cloth (gather, pleat, ease); below 100% less (only `stretch`) |
| style | `gather`, `gather(every=8cm, jitter=35%, seed=3)`, `pleat(12)`, `pleat(every=4cm)`, `pleat(12, stitched=15cm)`, `ease`, `stretch`; never chosen for you |
| `falloff=` | how much of the fullness has gone by the far end, 0% to 100%, or a percent profile `falloff=$Fade` |

A hang cannot form a fold narrower than 5 cm, so `gather(every=)` below 5 cm is named in the note
with the spacing the hang can form. A waistband goes below the `match()`: `Band = extend($Waist, 3.5)`.

Refused by name: no style; 100% (the cloth already lies flat); a gather, pleat or ease below 100%;
`stretch` above 100%; a falloff in centimetres or outside 0-100%; anything but `falloff=` after the style.

#### Cloth cut longer than the body: `length($A, $B, cm)`

A garment's rings lay its cloth on the body, so every length between them is the body's own and
nothing has spare cloth to fold. A real leg or sleeve is often cut longer than the body it covers,
and where it lands on something that holds it, the spare length stacks. Write how much longer the
cloth between two of the garment's rings is cut (shown on the Joggers and Sweater examples):

```gcgarment
# Joggers: the leg cut 1.75 cm longer than knee-to-cuff (FreeSewing Paco: 1.5-2 cm);
# the rib cuff grips the ankle, so the spare length stacks above it.
Leg_R = garment($Top_R, ..., $Knee_R, ..., $Ankle_R, loose=100%, fabric=$Fleece) {
  construct()
  band($Ankle_R, width=5cm, fabric=$Rib, cut=60.2%)
  length($Knee_R, $Ankle_R, 1.75cm)
}
```

Nothing moves as the cloth is laid. The hang rests the cloth at its cut, and the cut between the two
rings is that much longer along its lines, spread evenly from the first ring to the second. Write it
below `construct()`, in the garment whose rings it names (a leg's in the leg's block); only cloth inside
the tube between the two rings is lengthened, so one leg's length never reaches the other. The build's
note gives the points lengthened, at the hang's copy and at its own detail.

The extra length folds only where something holds the cloth below it: a gripping rib cuff, a band.
A trouser break and a long hem on the ground need a support under the cloth (a shoe, the floor) and
are not supported. A sleeve stacks above a rib cuff that grips the wrist even on a T-pose arm
(`length($Armhole_L, $Cuff_L, 1.75cm)`); the fall of a long sleeve down a hanging arm is not shown.
A sweatshirt body is not cut longer (FreeSewing Hugo and Sven: 0 cm); its blousing over the hem
band is girth, the band 0.85 of the hem.

Refused by name: one ring named twice; 0 cm or less ("a ring placed higher, not a length"); a percent;
anything but two rings and a length; a name that is no ring.

#### Named values: the knobs an author edits

Declare a number once at the top of the file and use it anywhere the file reads a number:
`HemDrop = value(22, 10..40)`, `BandWidth = value(4cm, 2cm..8cm)`, `CapeLength = value(74.5cm, 40cm..90cm)`. Write
`$BandWidth` where the number goes: `band($Waist, width=$BandWidth, fabric=$Twill, cut=100%)`, `move((0, 0, -$HemDrop))`. The span is the
range an editor may set it in; a value outside it, or a span in another unit than the value, is refused by name. A value may be
declared anywhere in the file; its name must not be another declaration's. The spelling is
`Name = value(<number><unit>, <low>..<high>)`.

### 5. Compose cloth and hard parts

Add sleeves, legs, bands or other garment pieces only after their shared boundaries are clear. Open
or extend cloth only through operations the installed help marks as implemented. Use guide operations
to say where a free edge goes and pull operations to remove slack; neither creates missing cloth.

**A strap between two places on an open edge.** `extend($Top@0.372, to=$Top@0.121, width=0.4cm)` grows
a strip laid over the body the shortest way on the edges' free side (over a shoulder, never under the
arm), on the skin, its full `width=` to each end. Each end goes `tuck=` behind its edge (1.2 cm
unless written) and is tacked there: `extend($Top@0.372, to=$Top@0.121, width=0.4cm, tuck=1.5cm)`. `fabric=`
names its own cloth and a `rim()` naming the strip finishes all its edges. Refused by name: `to=`
without `width=` (or the reverse), `tuck=` without `to=`, two places closer than twice the width, a
place on no open edge of the garment, a tuck longer than the cloth below its edge. More in
[straps, ties, loops](GARMENT-PIECES-AND-EDGES.md#a-strip-grown-between-two-edge-places-straps-ties-loops).

**A panel or cape cut from a tube.** Draw two lines ring to ring, then `cut($L, $R, keep)` keeps the
strip between them (the shorter way round) and cuts the rest away; plain `cut($L, $R)` takes that strip
out. Refused on a garment laid as one piece or drafted flat: build the panel there as a garment of
its own between two rings. More in
[keep the cloth between two lines](GARMENT-PIECES-AND-EDGES.md#keep-the-cloth-between-two-lines-cuta-b-keep).

Keep hard parts in Shape. Place a buckle, badge or row of spikes from its `.gcshape` entry and verify
its mounting face, orientation, gap and deformation. Armour is the largest use of this combination:
see [Armour is a garment](#armour-is-a-garment). Shape is optional for Garment, so a cloth-only
recipe should still build when Shape is absent, while a recipe that requests a Shape part should
refuse clearly.

Treat layers as geometry, not draw order. Leave explicit room where a shirt overlaps trousers, a
coat sits above a shirt, or a strap passes under a buckle. Hidden-body masks stop covered skin from
drawing; they do not create physical separation between two garments.

### 6. Choose deformation after the rest fit works

Once the static result is right, build a skinned result if it must follow the source skeleton. Check
the transferred weights at shoulders, armpits, elbows, hips, crotch and knees. Rigid parts need their
own intended stiffness rather than blindly bending like the cloth below them.

Build a MetaHuman outfit only when the source is a MetaHuman and refitting is part of the job. Verify
it first on the source body, then on at least one materially different compatible body. Compare the
refit with the source-body control: an error already present on the source is not evidence that the
refit introduced it.

Finally, put the generated wardrobe item on the character through the character's `.gc`. That is the
point to test the whole presentation with hair, face, other clothing and the actual animation set.

### 7. Rebuild from the source and keep the evidence

Change the `.gcgarment`, rebuild, inspect the generated result and save it. A generated asset carries
provenance back to its source and body, but its reflected `.gc` does not replace the garment recipe.
Keep the recipe and every referenced Shape source in version control with the project.

Reload the saved outputs in a fresh editor state before calling the work durable. See
[validation](VALIDATION.md) for the wider persistence, performance and package gates.

## Armour is a garment

Armour is built with **Garment and Shape together**, never as loose Shape meshes placed by hand
(those do not fit the body or follow the skeleton):

- **Garment owns everything that wraps the body.** It fits each layer to the body, stacks the layers
  with clearance, skins them to the skeleton, and gives the hard parts a place to sit.
- **Shape owns everything hard.** Plates, cops, buckles, rivets, studs and edge rolls are `.gcshape`
  parts. The garment imports them and seats each one on its cloth. The part's geometry stays in its
  own file; the garment only says where it goes and passes it values.

### Plan the layers from the skin out

```text
body (a MetaHuman or custom body, clean, in its authoring pose)
└─ under-layer ........ shirt, gambeson, trousers: garments with fabric thickness
   └─ mail ............ a garment wearing a mail material
      └─ plate ........ a thick, closely fitted garment shell (cuirass, faulds), or
      │                 Shape plates seated on rings (pauldrons, couters, vambraces, poleyns)
      │    └─ rivets, rolled edges, studs: Shape parts in rows along rings
      └─ straps and belts: garments cut open and extended, through Shape buckles
         └─ tabard, surcoat, cape: garments over the lot
```

For each piece, decide which of three constructions it is:

| Piece | Construction |
|---|---|
| Something that wraps the body and bends with it: gambeson, mail, leather, tabard | A `.gcgarment` between two rings, with `fabric=` or `thickness=`. Skinned: it bends with the skin under it. |
| A shell that follows the body closely: cuirass, back plate, faulds | A garment with `loose=0%` and a plate `thickness=`, its rings expanded to clear everything under it. |
| A rigid piece that must not bend: pauldron, couter, poleyn, gorget plate, helmet parts | A `.gcshape` part placed with `add($Parts.Entry, at=$Ring@u, stiffness=100%)`. On a skinned build it moves as one piece, and the cloth under it moves with it. |
| A row of the same hard part: rivets, studs, scale plates, lames | `add($Parts.Entry, along=$Ring, repeat=N)`. N copies evenly round a ring. |
| A strap through a buckle | A garment cut open (`cut($Front)`), `extend`ed into a tail, `guide`d through the buckle's socket, then `pull`ed snug. |
| A real seam down a garment: a skirt's side seams, a coat's back seam | Cut the cloth open down a line (`Back = cut($Side)`), then sew the two sides (`sew($Side, $Back)`). The garment is whole again, and `press($Side, 1cm)` and `stitch($Side, offset=0.6cm)` treat that line as a seam. |
| A facing cut to follow its topstitching: the jeans' fly facing curving in with the J to the foot | `press($FlyL, -3.195cm, follow=($J1, $J2, $J3, $J4, $J5, $J6, $J7), margin=0.68cm)`, the stitched rows drawn above it as ordinary two-place lines. The rows, the margin, the refusals and which way the stack hangs (a `follow=` press is a facing, hanging inward) are in [the press section of the pieces-and-edges guide](GARMENT-PIECES-AND-EDGES.md#which-way-a-pressed-seam-stands-plain-and-follow). |
| A pressed crease down a trouser leg or a sleeve | Draw the line on the cloth and press it with no width: `CreaseR = line($Top_R@0.75, $Ankle_R@0.75)` then `press($CreaseR)`, above `settle()`, in the garment that hangs. The fabric says how a pressed crease holds: `crease=` on `fabric()`, the FAST press test's angle (the weft strip's for a crease down the warp). The hang rests the line folded 180 less it, a ridge out from the body; the note says how far it folded as hung. A seam is pressed with its width, never as a crease. |
| A lapel, a turned-up cuff, a pocket flap turned back | Grow the strip past its edge with `extend`, then turn it back with `fold`. The build lays the fold as a start pose over the cloth it grew from. A turned-up cuff on a sleeve (cloth grown from a whole ring) is held by its own hoop, and the hang makes its turn; every other fold (lapel, collar, pocket flap) stays that start pose, moved by the hang only within about a centimetre. Unpressed, a turn rests flat (a cuff's stays near where it was laid) and a lapel stands open: no canvas or roll-line tape holds it. Pressed with `press` (no width) below the fold, the turn is steam-set: its hinges rest at 180 less the fabric's measured `crease=`, so state that on the fabric (a pressed fold in a fabric without it is refused by name). A pressed lapel is a set crease, not a tailored soft roll. A faced fold is one ply in the hang; its visible edge and the roundness of its turn are mesh-finishing rules. A collar on a stand (`fold(..., stand=)`) is never pressed: its hinges rest at the turn it is laid at. Ask the installed help for the exact spelling. |
| A collar, cuff, placket or waistband that stands stiffer than the shirt | `Collar = extend($Neck, $Depth, fabric=$Fused)` with `Fused = fabric(...)` stating the interlined laminate as one measured cloth (weight, thickness, bending length, stretch, shear, each marked measured / derived / author's); `fold($Collar, stand=)` reads it and doubles it as a faced collar. Naming the cloth's own fabric changes nothing. |
| A knit neckband or rib band on an edge | `band($Neck, width=2cm, fabric=$Rib, cut=75%)`. A rib neckband is cut 70-80 % of the neckline (three sewing guides; 75 % for a 75-100 % stretch rib) and sewn on stretched. Hung, it lies along the body's own slope at the neckline and hugs it; cut at 95 % (a knit binding's figure) the 2 cm band stands up about 21 degrees steeper than the cloth. A waistband that ends at a fly takes `ply` beside `ends=$Fly, over=$FlyL, lap=3.2cm` (refused without them): its UNDER end runs `lap=` past the opening as its own doubled cloth beneath the over end, which stops flush at the fly's edge, the two plies 2 x the fabric's `thickness=` apart mid to mid; without a button it rests by its seam and by contact. `button=1.28cm` with `ply` places the button along the lap from the opening (refused outside the lap or without `ply`): `settle()` ties the over end to the under end there, mid-width, at their stack; the rest of the lap is held by its seam and contact. A lapped fly takes the same word, `sew($Fly, $FlyL, over=$FlyL, lap=1.2cm, ply)` (refused without `over=` and `lap=`): the fronts are not welded down the fly. The over front's fold is a free edge lying on the under front's underlap, the stack apart (half the fold's plies plus half the underlap's one, each the fabric's `thickness=`), and the crotch seam is sewn below the fly's foot. Only the underlap's root holds it (a zip, bar tack or J topstitch does not hold it), so a hung fly can gape. |
| A garment's own hem turned as real cloth (a tee's coverstitched hem) | Per edge, below `construct()`: `rim($Cuff_L, turned(2.54cm), ply)`, the same words as `patch(..., hem=(d, once), ply)`. It builds as the relief of two layers. Needs a fabric with `crease=` and a hem turned once; refusals and the example fixture are in [the edge section of the pieces-and-edges guide](GARMENT-PIECES-AND-EDGES.md#a-hem-turned-as-real-cloth-ply-on-an-edge). The stitching is the file's own `stitch` rows. |
| A piece cut RAW and sewn flat (a jeans label), or a strip folded to plies (a belt loop) | `Loop1 = patch($L1Out, $L1Top, $L1In, $L1Foot, turn=0, ply)`, or `layers=3` for three plies, then `stitch` rows on its sides and `tack` across its ends. The words (`turn=0`, `layers=`, `ease=`, `gap=`), the example and every refusal are in [the belt loop part of the pieces-and-edges guide](GARMENT-PIECES-AND-EDGES.md#a-belt-loop-a-raw-strip-folded-to-plies). |
| A bar tack (the fly's base, a pocket corner, a belt loop's end) | `tack($J5@1, length=0.95cm)`, after the row's `stitch($J5)`: a place written as any place on a line or ring (`$Line@u`, `$Line@32cm`), centred there along the row (on past its end along its last span), and its declared length (bar tacks are 6.4-9.5 mm commonly). Built at `settle()` as needle ties through EVERY layer under each hole, at the row's `every=`, each pair at its derived stack, its note giving holes, layers and ties. It moves no cloth. Refused by name: no `length=`, a length of zero, another setting, and a place that is not `$Line@u`. The row must be stitched (its holes come from the resolved row), and it is tied only on a garment with declared plies. |
| A panel let into an opening | `cut($Left, $Right)` takes the cloth between two lines out; `Fill = extend($Left, cm)` grows new cloth across the opening from one edge, a little more than the opening is wide; `sew($Fill, $Right)` joins its end to the other. Where the two edges differ in length — a slanting hem, a shaped panel — write `sew($Fill, $Left, match=ease)`: end to end, the longer eased onto the shorter. Grow the new cloth from the longer edge, so the longer of the two sewn edges is the loose one. Sewing the two edges of an opening straight together is refused where a ring holds the cloth: taking a garment in is a smaller ring. |
| Two tails tied: a knotted shirt front, a sash | Two tails `extend`ed from edges, two `guide`s through the same points with `@over` on the one on top at each (a half knot is three, taking turns), then `pull($A, $B)` both; `settle(time=1)` after it runs Chaos at build time to author the hanging pose. Runtime simulation is selected separately by `[as=cloth]`. Ask the installed help for the rest, and inspect whether the knot actually cinches and retains its crossings. |
| A sash or robe tie that reads as a knot | Declare it: `Knot = constraint(at=, facing=)`, then `guide($EndA, $Knot@wrap, place)` and `guide($EndB, $Knot@wrap, place)` — a square knot, laid by folds; `$Knot` bare on one end, a half knot. The ends come to it from either side, a cut wide enough apart for each to go round the other. |

Layers are geometry, not draw order. Each outer layer's rings must stand further off the body than
the inner layer's clearance plus its thickness. Hidden-body masks do not separate two garments.

### An armour template: gambeson, cuirass, pauldron and rivets

Two files: the Shape parts, then the garment that fits the layers and places them. **This is a
template:** `/Game/Warrior/...` stands for your own body and folders, and the points were measured on
a T-pose test body with the render tool's hit query. Put your body's path in `mesh:`, measure its
rings, and never reuse these numbers. To build armour as it ships, start from the complete recipes
`Docs/Examples/Gambeson` and `Docs/Examples/LeatherArmour`.

The Shape library holds the hard parts. Each part is modelled at the origin with its **mounting face
at z=0**. The garment seats that face on its cloth, with +Z pointing out of the body, +Y up the body
and X along the ring.

```gcshape
gcshape 1  into:/Game/Warrior/Armour/Parts  smooth:0.02

# Hard armour parts for garments to place. Mounting face at z=0, +Z out of the body.
build { }

S = shape('/GraphCodeShape/Presets/Solids')

PauldronRadius = 9      # the cap's reach round the shoulder
PauldronRise = 5        # how far its crown stands off the shoulder
Plate = 0.25            # steel thickness
RollRadius = 0.4        # the rolled edge round the rim
RivetHead = 0.45

# The rolled edge: a ring of round bar lying on the rim.
Roll = mesh() {
  circle(radius=$RollRadius)
  revolve(offset=$PauldronRadius)
}

# A shoulder plate turned from its profile: rim, falling shoulder, crown. `capped=false` keeps the
# turned curve an open surface, and `shell` gives it thickness; the default `revolve()` would close it
# to the axis and `shell` would hollow a solid. A finished pauldron is several overlapping lames;
# build and review this entry against the reference.
Pauldron = mesh() {
  curve(($PauldronRadius, 0), ($PauldronRadius * 0.8, $PauldronRise * 0.5), ($PauldronRadius * 0.4, $PauldronRise * 0.9), (0, $PauldronRise))
  revolve(capped=false)
  shell($Plate)
  add($Roll, at=(0, 0, $Plate / 2))
}

# A rivet as it shows on the outside: a domed head. The shank is inside the plate and never seen.
Rivet = mesh() {
  add($S.Dome, r=$RivetHead, h=$RivetHead)
}
```

The garment fits the layers and places the parts:

```gcgarment
gcgarment 1  mesh:/Game/Warrior/SM_Body  into:/Game/Warrior/Armour

build {
  SM_Gambeson = $Gambeson
  SM_Cuirass = $Cuirass
}

Quilted = fabric(thickness=1.2)

Neck = ring((0.095, 6.051, 149.589), (5.779, 2.123, 150.916), (-0.095, -6.038, 150.916), (-5.589, 2.494, 150.916)) {
  expand(1)
}
Hips = ring((0, 9.8, 86.4), (0, -11.4, 87.4)) {
  expand(2)
}
Armhole_L = ring((24.158, 4.407, 141.063)) {
  expand(2)
}
Armhole_R = ring((-24.158, 4.407, 141.063)) {
  expand(2)
}
Wrist_L = ring((68, 3.0, 139.5)) {
  expand(1.5)
}
Wrist_R = ring((-68, 3.0, 139.5)) {
  expand(1.5)
}
# The plate stands clear of the quilting: its rings sit further off the body than the gambeson's
# clearance plus its 1.2 cm wall. Four points keep the chest ring level near the armpits.
Chest = ring((0.106, 12.638, 133.627), (14.968, 6.784, 134.474), (0, -10.554, 134.347), (-14.742, 7.020, 134.440)) {
  expand(3.5)
}
Waist = ring((0, 9.8, 105), (0, -9.8, 105)) {
  expand(3.5)
}
RivetLine = ring($Chest) {        # a copy of the chest ring, 1.5 cm down the body
  shift((1.5, 0, 0))
}
Shoulder_L = ring((32.341, 4.145, 140.638))

Armour = shape('/Game/Warrior/Armour/Parts/ArmourParts')

Sleeve_L = garment($Armhole_L, $Wrist_L, loose=80%, fabric=$Quilted)
Sleeve_R = garment($Armhole_R, $Wrist_R, loose=80%, fabric=$Quilted)

Gambeson = garment($Neck, $Hips, loose=60%, fabric=$Quilted) {
  cut($Armhole_L)
  add($Sleeve_L)
  cut($Armhole_R)
  add($Sleeve_R)
  add($Armour.Pauldron, at=$Shoulder_L@0, stiffness=100%)
  construct()
  relax(1)
}

Cuirass = garment($Chest, $Waist, loose=0%, thickness=0.25) {
  add($Armour.Rivet, along=$RivetLine, repeat=24)
}
```

What a dry run reports, and what it teaches:

- Every ring on the torso should read `looking down`. A chest ring through one or two points tilts:
  see the ring checks in step 3.
- `would place $Armour.Pauldron at $Shoulder_L@0 ... on SM_Gambeson` and
  `would place $Armour.Rivet x24 along $RivetLine ... on SM_Cuirass`: the parts found their cloth.
- A part is never sunk into cloth: it sits on the outermost cloth under it, and the cloth under it is
  pressed onto it ([below](#the-cloth-under-a-plate-goes-with-it)). A negative `gap=` counts as 0.
- A copied ring such as `RivetLine` "floats off the body": that is expected, and the rivets still seat
  on the cuirass under it.
- Read each part's build line: a clean one names no problem, and `volume` must be positive.

This is a working method, not finished armour. The pauldron here is one plate with a rolled edge,
standing in for a set of overlapping lames. Build the whole set to the reference, pose it, render it and
judge it, as [ASSET-QUALITY.md](ASSET-QUALITY.md) requires.

### Parts across the whole garment: Shape's array words

A part's `add()` takes every word Shape's `add()` takes to make copies, meaning what Shape's grammar
says it means, with the garment's cloth as the surface and its rings as paths. Only one of `at=`,
`along=`, `scatter=` and `onto=` says where. Every copy is seated on the outermost cloth where it lands
and lies flush on it, unless `orient=keep`.

```gcgarment
Brigandine = garment($Chest, $Waist, loose=0%, thickness=0.6) {
  add($Hardware.Rivet, repeat=(7, 5), spread=(70%, 80%), onto=-Y)   # rows cast at the front
  add($Hardware.Rivet, repeat=(7, 5), spread=(70%, 80%), onto=+Y)   # and at the back
}

Studded = garment($Chest, $Waist, loose=0%, thickness=0.4) {
  add($Hardware.Stud, scatter=60, apart=3.0, seed=4)                 # all over, none closer than 3 cm
  add($Buttons.Badge, at=$Placket@0, repeat=5, step=(0, 0, -4.5))    # five buttons down the front
}
```

- `scatter=` draws over the whole garment's outside, by area. `onto=` casts a grid at it along a
  direction — `onto=-Y` travels toward -Y, so it lands on the front — and needs no `[ ]`: the garment
  chooses its outside.
- `repeat=` with `step=` or `spread=` after an `at=` grows a lattice from that one place, in the body's
  frame, each copy seated where it lands. A copy that lands off the cloth is left out and the build says so.
- `along=$Ring, repeat=N, spread=30%` fills 30% of the ring, centred on its `@0`.
- `jitter=(move=, turn=, scale=)` and `seed=` work on all of them. A misused word is refused in
  Shape's own words, naming the part.
- Copies take no name, and one `add()` places at most 1000.

### Plates that take the shape of the cloth under them

A rigid plate seated at one point stands off a torso that curves away from it. A part that should
lie on the cloth says so in its own file: it declares a `Host` parameter and conforms to it. The
garment hands it the outside of the cloth under each copy, in the part's own frame, and builds it
once for each copy. By itself the part lies on its default, here a flat sheet at z=0, so it still
builds and previews as a flat plate.

```gcshape
Flat = mesh() {
  rect(w=200.0, h=200.0)
  fill()
}
Splint = mesh(Host = $Flat) {
  rect(w=4.5, h=18.0)
  extrude(height=0.3)
  conform(to=$Host, project=-Z) [bottom, carry=!bottom, smooth=3.0]
}
```

```gcgarment
Belly = ring((0, 11.2, 119.5), (0, -10.2, 119.5)) {   # level: a front and a back point
  expand(1.5)
}
Splinted = garment($Chest, $Waist, loose=0%, thickness=0.8) {
  add($Hardware.Splint, along=$Belly, repeat=16)
}
```

- `project=-Z` lands the back straight down onto the cloth. `carry=!bottom` moves the rest of the
  plate with its back, so it keeps its thickness. `[smooth=]` sets how finely the back is cut first, so
  it can follow the curve.
- The garment never writes `Host=`; one written there is refused. `gap=` still lifts the fitted plate.
- The build says how the copies fitted, once for each thing said, including any `[smooth=]` owed.
- Hang a row that should stand flat from a ring that reads `flat` in the build's ring report, such as
  one drawn through a front and a back point (flat is not level: that ring is the shortest cut through
  its two points, so it slopes with a sloping body). A chest ring drawn through four points follows the body
  between them and dips under the arms, and a copy of it keeps the dip: splints hung from one
  can end up several centimetres apart in height.

### The cloth under a plate goes with it

This is automatic. Every part holds the cloth under it, as stiffly as its `stiffness=` says. Fabric
riveted to a plate goes where the plate goes, and the fabric between plates stays free:

- **At rest, the cloth under the part takes its shape.** Where the part's back lies over the cloth, the
  cloth is pressed onto it: in where the part dips into the cloth, out where it stands off. A flat plate
  on a round belly has the padding under it pressed flat to meet it, where before the plate touched at
  one point and stood off at its sides. The part itself does not move. A fitted splint already matches
  its cloth, so nothing moves.
- **In motion, that cloth moves with the part.** On a skinned build the cloth under a part takes the
  part's own weights, so when the body bends under a plate the two go together instead of parting, or
  the padding coming up through the plate.
- **Both ease back across a border**, measured along the cloth. In motion it is `hold=` wide, 3 cm
  unless written, so a rivet grips only the cloth round it and the fabric between plates stays free.
  At rest, a part with no `hold=` written widens its own border until the cloth bends no tighter than
  its fabric does easing back from how far the part pressed it: `√(6 · bend · lift)`, never under
  3 cm. `bend` is the fabric's `bend=` (the geometric mean of along and across), or 3 cm where the
  fabric states none. A flat plate standing 1.76 cm off a round belly eases back over 5.6 cm; a
  rivet, which presses almost nothing, over 3 cm. A stiffer fabric bridges further.
- **A written `hold=` is both borders**, at rest and in motion, never widened. `hold=0` holds
  nothing, and the part is lifted clear of the cloth as it was before.

```gcgarment
Armour = shape('/Game/Warrior/Armour/Parts/ArmourParts')

Vest = garment($Chest, $Waist, loose=0%, thickness=1.0) {
  add($Armour.Plate, at=$Belly@0)                # holds the quilting under it; the rest border is derived
  add($Armour.Plate, at=$Back@0, hold=6cm)       # 6 cm at rest and in motion
  add($Hardware.Badge, at=$Arm_L@0, hold=0)      # holds nothing: lifted clear, as before
}
```

- The cloth is never pressed into the skin. What the skin stops lifts the part instead, and the build
  says by how much.
- A part at `stiffness=` below 100% presses the cloth part of the way and is lifted the rest; at 0% it
  holds nothing. A part a `guide()` or `pull()` laid cloth against, or a part that bends, presses no
  cloth but still holds it in motion.
- The build line says, for each add, how many points of cloth it holds, how far it pressed them in and
  out, and how many it eases back across its border — and, where the rest border was widened, how
  wide, from what lift and what bending length.

### What Garment and Shape cannot do for armour yet

- **A plate is fitted to the cloth under it, not to a region of the body**, and only a copy resting on
  cloth is fitted: a part on an accessory or at another part's point keeps its own shape.
- **Skinning alone has no secondary cloth motion.** Tabards, capes and mail skirts built
  `[as=skeletal]` or `[as=outfit]` follow bones. Use `[as=cloth]` with `hang()` for simulated cloth,
  and validate each combination of cloth and attached armour in motion.
- **Thin curved plates in Shape have one working route**, the pauldron's above: an open profile,
  `revolve(capped=false)`, then `shell`. The others have known traps: see
  [ASSET-QUALITY.md](ASSET-QUALITY.md#choose-the-operation-for-the-form).
- **A single part is placed on a ring, or on the open edge of a cut or extension.** Copies can go
  anywhere over the cloth (above), but naming one place on it (`$Garment@(u, v)`) and choosing part of
  the cloth for copies (a `[ ]` on a garment's `add()`) are not built.

### Test armour in motion

Build `[as=skeletal]` once the static fit is right. Pose the character with the arms raised, forward
and crossed, the torso bent and twisted, and a walk, run and attack. Rigid plates must not cut into
each other or the layers under them at the shoulders, elbows, hips and knees. That is where plates
are split into lames, and where you leave the clearance. Record which extreme poses you accept.

## A skirt: wrap, band, ties, hem

A skirt is one garment from a waist ring, over a hips ring, to a hem ring. Start here, then add a wrap, a band, ties, a hem, layers
and a fitted waist below.

```gcgarment
gcgarment 1 mesh:/Game/__MCPTests/Human/MH_RigProbe into:/Game/__MCPTests/Garment/FirstSkirt
# Ring numbers belong to this body; take yours from gc_render. A hem ring is a copy of the hips round, moved down and out.
Wool = fabric(weight=400, thickness=1.5mm, stretch=(2.96%, 4.68%), shear=40.69, stiffness=(2.4, 2.0), friction=0.6)
Waist = ring((0, 12.8, 110.2), (-1, -4.8, 110.1)) { expand(2) }
Hips = ring((0.034, 13.268, 92.301), (8.066, -10.624, 90.959), (-8.150, -10.587, 90.959)) { expand(1.5) }
HipsRound = ring((0.034, 13.268, 92.301), (0.043, -8.795, 90.763)) { circular() }
Hem = ring($HipsRound) {
  move((0, 0, -40))
  expand(28)
}
Skirt = garment($Waist, $Hips, $Hem, loose=100%, fabric=$Wool) {
  construct()
  settle(time=3)                         # hang it for 3 s so it lies as cloth does
}
build {
  SM_Skirt = $Skirt
}
```

A ring is a round on the body (two or three points found on it, `expand(cm)` clear of the skin), a garment is cloth through its rings,
and `build { }` names the asset each garment becomes. Every other skirt below changes this one.

### A wrap skirt

Two routes build a wrap skirt on the T-pose test body:

- **The skirt cut open down a slanting line**, both edges finished. The garment is laid as one piece for the cut. The two edges meet; nothing laps.

```gcgarment
# From the test fixture WrapSkirt, written for a T-pose test body; the numbers are that body's, take yours from gc_render.
Skirt = garment($Waist, $Hips, $KneeHem, loose=100%, fabric=$Cotton) {
  construct()
  Wrap = line($Waist@0.06, $KneeHem@0.16)   # the wrap's front edge, slanting from the waist to the hem
  cut($Wrap)
  rim($Wrap, turned=1cm)
}
```

- **A lap grown from a line drawn on the cloth**, riding the skirt as a patch pocket does, its far edge
  free. The shipped [LongCoat](../Examples/LongCoat/LongCoat.gcgarment) grows its double-breasted lap
  the same way, its width a profile: `Lap = extend($LapRoot, $LapWidth)`. (Two free fronts that part below the waist: [next section](#a-wrap-skirt-grown-over-the-cut).)

```gcgarment
# From the test fixture OverlapWrapSkirt (WrapSkirt's rings and garment line), written for a T-pose test body; take your numbers from gc_render.
  Lap = line($Waist@0.06, $KneeHem@0.16)   # where the wrap's panel is sewn on, slanting from the waist to the hem
  Overlap = extend($Lap, 14)                # the panel, lapped over the skirt and riding it, its far edge free
  rim($Overlap, turned=1cm)
```

**Which way the lap grows.** Off a line drawn down the cloth it grows round the garment the way its rings count; off a line drawn round
it, up toward the first ring. No word chooses the other way. The count comes from the header's `reference:` (a point; unwritten,
`(0, 0, 0)`): the skin is walked from it and each ring is turned by the side it reaches. Moving `reference:` to a ring's other side turns
that ring's count, and with it every `$Ring@u` place on it, every strip grown round, and which side of a cut is `$Line` (the side whose
cloth runs the way the rings count). Set it before you write places, and read each ring's line in the dry run.

A lap off a drawn line needs the garment laid as one piece. A garment cut at rings is; one cut at no ring and not joined is laid as one
piece by itself, as both skirts above are.

**Limits:**

- The lap lies 0.10 cm over the skirt at its foot and sides, bowing to about 0.6 cm at its free edge, drawn two cloths thick. It takes no
  `gap=`; only the cloth grown `over` the cut does. The build's note gives the number.
- In the build's own hang the lap rides the skirt: none of its points is simulated.
- In an `[as=cloth]` asset the lap is a piece of its own, tied to nothing. On the held side of the `hang(from=)` ring it is held as the
  skirt is; past it, it is free. Two layers that start closer than the asset's contact can pass through each other (see [what the asset
  is written with](#fit-skinning-and-collision-are-different-claims)), so a lap built this way can flicker when the character walks.
- Cloth grown from a cut's side grows straight on, without looking at the body, so an over-front grown so stands off flat and runs below the
  hem. For two free fronts, one over the other, parting below the waist, use `extend(..., over)`.

### A wrap skirt grown over the cut

Cut the skirt open down the front and grow the over-front from one side of the cut with the bare word `over`:
`Over = extend($Wrap, $Overlap, over)`. It lies over the cloth past the cut, welded at its root, free below the waist. A waistband that
follows it is `band($Waist, width=3.2cm, fabric=$Cotton, cut=100%, ends=$Wrap)`, with no `over=` or `lap=`. Spellings, the example and every
refusal are in
[GARMENT-PIECES-AND-EDGES.md](GARMENT-PIECES-AND-EDGES.md#cloth-laid-over-a-cut-extend-over-and-a-band-that-follows-it); a wrap gown
whose wrap runs from neckline to hem is in the same guide.

### A band shows; a turned edge does not

A `band()` is cloth of its own, in its own fabric and thickness, laid over the garment's edge. A turned or faced edge, `rim($Waist,
turned(3cm))` or `rim($Waist, turned=3cm)`, is the garment's own cloth turned to the inside, so from outside it reads as the plain top of
the garment. For a waistband that shows, write `band()`. With a fabric that states a stretch across (`stretch=(along, across)`) the band is
a piece grown past the edge, cut shorter by that stretch and sewn on (the rib band in the table
[above](#plan-the-layers-from-the-skin-out)); with no stretch across, or a pair of widths, it is drawn onto the finished cloth over the edge.

```gcgarment
# A woven waistband. Source: Plugins/GraphCode/Docs/Examples/CargoTrousers/CargoTrousers.gcgarment, line 221.
  band($Waist, width=4.13cm, fabric=$Twill, cut=100%)
```

When a positive stitch offset walks off the cloth at its first ring, use the negative offset named in the refusal.

### A strap between two edges

`extend` with `to=` grows a thin strap, tie or loop between a place on one open edge and a place on another (or the same) edge. It is laid
over the body the shortest way on the edges' free side and sewn into both, each end running `tuck=` (unwritten 1.2 cm) behind its edge.

```gcgarment
  StrapR = extend($Top@0.372, to=$Top@0.121, width=0.4cm, tuck=1.5cm)   # a slip's strap, front edge to back edge over the shoulder
  rim($StrapR, falloff=0cm)                                                # optional: a square-edged strap
```

`to=` and `width=` come together; `fabric=` gives the strap its own cloth. Refused by name: `to=` without `width=` and the reverse, `tuck=`
without `to=`, a place on no open edge, two places closer than twice the width, a tuck longer than the cloth below its edge. Full list in
[GARMENT-PIECES-AND-EDGES.md](GARMENT-PIECES-AND-EDGES.md#a-strip-grown-between-two-edge-places-straps-ties-loops).

### A waistband that runs on into ties

A band whose ends are ties is a garment of its own, a sash: two rings at its top and foot, cut open at the front, each side of the cut
`extend`ed into a tie, the two tied in a declared knot.

```gcgarment
# From the test fixture RobeTie, written for a T-pose test body; the numbers are that body's, take yours from gc_render.
Sash = garment($WaistLow, $WaistHigh, loose=0%, thickness=0.3, fabric=$Fleece) {   # a terry sash, 3 mm
  construct()
  Front = line($WaistLow@0+5cm, $WaistHigh@0+5cm)
  Back = line($WaistLow@0-5cm, $WaistHigh@0-5cm)
  cut($Front, $Back)                     # open 10 cm at the front, where the ends come round to the knot
  EndA = extend($Front, 45)
  EndB = extend($Back, 45)

  Knot = constraint(at=(0, 12, 103), facing=(0, 1, 0))   # where it is tied, and which way is out of the body
  guide($EndA, $Knot@wrap, (-10, 13, 62))   # A goes once round B there, then hangs toward its place
  guide($EndB, $Knot@wrap, (10, 13, 62))    # and B once round A: a square knot
  pull($EndA, $EndB)
}
```

A sash that lies over the skirt says so on its garment line with `over=`, which names garments of the same file (anything else is
refused), as a coat names the shirt under it: `CoatBody = garment($CoatNeck, $CoatHips, loose=$Hang, fabric=$Wool, over=$Shirt) {`. The sash
is not sewn to the skirt.

A waistband that overlaps and buttons in front is a band:
`band($Waist, width=4cm, fabric=$Denim, ends=$Fly, over=$FlyL, lap=3.2cm)`, with `ply` and `button=` as in the row
"A knit neckband or rib band on an edge" [above](#plan-the-layers-from-the-skin-out).

**Which way the ties come into the knot** (the rule a declared knot refuses by):

- Each end grows from an edge that runs within about 45 degrees of the knot's up, as the sides of a cut
  down the band do, so it comes into the knot from the side. An end grown from an edge lying across the
  up (the waist's own edge, a band's top) would come in from above or below, and is refused:
  "grows from an edge lying across '$Knot''s up".
- The two ends grow on opposite sides of the knot: "grow on the same side of '$Knot'; each end comes to
  a knot from its own side" is the refusal.
- The knot's up is `up=` on the constraint, else the world's up made square to `facing=`.
- Ends that hang down into a knot are tied the other way: two guides through the same points (the
  "Two tails tied" row [above](#plan-the-layers-from-the-skin-out)).

### Knots

Two knots are built: the declared knot, `@wrap` on both ends a square knot and on one a half knot, laid by folds; and the guided knot, two
guides through the same points with `@over`, then `pull`. There is no bow. A `settle()` after a knot hangs only the knot's two ends, never
the garment, for its `time=` (at most 10 seconds of hang), within a budget of two minutes of the editor's clock. Past it the build is
refused: "the knot did not settle in Chaos: its budget of 120 s of frames ran out". A knot that keeps running out is kept as laid by its
folds with `settle(off)`, which hangs nothing.

### A narrow hem, and a top that narrows

A shirt's or blouse's narrow hem, a quarter inch turned twice, three plies: `rim($Hem, turned(0.635cm, twice))`
([edge kinds](GARMENT-PIECES-AND-EDGES.md#declare-the-kind-of-the-edge)). For every edge of the garment, as the shipped LinenTunic and
ButtonShirt examples do, `construct(rim=(turned=0.635cm, layers=3))`.

On rings the cloth is already taken in between them: a waist ring smaller than the hip ring narrows the
skirt. To shape it as a tailor does, cut darts and sew them shut; a dart is `cut` and `sew`, no new word:

```gcgarment
# One of four darts, its press toward the centre. From the test fixture DartedSkirt, written for a T-pose test body; take your numbers from gc_render.
  FrontRight = line($Waist@0.12, $Hem@0.12)          # a line of cloth down through each dart, waist to hem
  DartFR = line($FrontRight@0.17, $Waist@0.12)       # each dart from its tip up to the waist: 9 cm in front, 13 at the back
  DartFROther = cut($DartFR)
  sew($DartFR, $DartFROther)
  press($DartFR, -0.8cm)                             # pressed toward the centre
```

### A waist that follows the body

`expand(cm)` pushes a ring out evenly, so a plain waist ring stands off the skin wherever the body is hollow (a lower back, a belly). Write
`expand(0.4cm, follow)` and the ring keeps that clearance from the skin at every point round, so the waist lies against the body with no lip.

```gcgarment
# Change the first skirt's waist ring (its Waist) to this; nothing else changes.
Waist = ring((0, 12.8, 110.2), (-1, -4.8, 110.1)) { expand(0.4cm, follow) }
```

- Use it for a waist worn on bare skin. For a waist that sits over a tucked top keep `expand(2)`.
- 0.4 cm is one inch of circumference ease divided by 2 pi, the clearance of a planar waistband; take another value of at least 0.1 cm for
  a looser or tighter waist. On the test body the gap to the skin at the waist fell from up to 2.5 cm (`expand(2)`) to under 1 cm.
- The ring is found through one or two points, `smooth=` is 0% or unwritten, and `expand(cm, follow)` is its only size or shape word
  (`rotate` may be added). Refused by name: a floating copy `ring($Other)`, more than one expansion, `circular()`, `width()`, a ring found
  through three points or more, a clearance under 0.1 cm.
- After a completed hang the build's note lists each opening's largest gap to the skin and warns where it stands more than the ring's ease
  plus 0.7 cm off the body, naming `circular()` when that ring bridged a hollow. A followed waist can still warn a little below its rim,
  where the skirt leaves the waist for the hips.

### Three skirts on one waist: the three-layer flare

A sheer, layered skirt is three garments that share one waist and one body, each hung on its own. Longer layers lie under shorter ones,
each names the layers beneath with `over=` (inner layers first), and only the outermost carries the waistband. Each hem is its own ring cut
from the same round hip section, the shorter layers flaring out faster.

```gcgarment
gcgarment 1 mesh:/Game/__MCPTests/Human/MH_RigProbe into:/Game/__MCPTests/Garment/FlareLayers
build {
  SM_FL3Lining = $LongLayer
  SM_FL3Middle = $MiddleLayer
  SM_FL3Outer = $OuterLayer
}
LiningSilk = fabric(weight=27, thickness=0.141mm, stretch=(2.067%, 8.267%), shear=14.057, stiffness=(1.700, 1.242), friction=0.15, weave=plain, gauge=(52, 40), fibre=silk, colour=#B28489)
MiddleSilk = fabric(weight=51.67, thickness=0.20mm, stretch=(2.067%, 8.267%), shear=7.24, stiffness=(1.633, 1.500), friction=0.20, weave=plain, gauge=(49.7, 42.1), fibre=silk, colour=#795062)
OuterSilk = fabric(weight=51.67, thickness=0.20mm, stretch=(2.067%, 8.267%), shear=7.24, stiffness=(1.633, 1.500), friction=0.20, weave=plain, gauge=(49.7, 42.1), fibre=silk, colour=#493049)

Waist = ring((0, 12.8, 110.2), (-1, -4.8, 110.1)) { expand(2) }
Hips = ring((0.034, 13.268, 92.301), (8.066, -10.624, 90.959), (-8.150, -10.587, 90.959)) { expand(1.5) }
HipsRound = ring((0.034, 13.268, 92.301), (0.043, -8.795, 90.763)) { circular() }
LongHem = ring($HipsRound) {
  move((0, 0, -42))
  expand(25)
}
MiddleHem = ring($HipsRound) {
  move((0, 0, -22))
  expand(18)
}
ShortHem = ring($HipsRound) {
  move((0, 0, -5))
  expand(11)
}
OuterGuide = ring((0, 14.202, 102), (-9.825, 11.225, 102), (-15.391, 1.4, 102), (-8.067, -6.667, 102), (0, -6.798, 102), (8.066, -6.666, 102), (15.386, 1.4, 102), (9.824, 11.224, 102)) { expand(1.5) }

LongLayer = garment($Waist, $Hips, $LongHem, loose=100%, fabric=$LiningSilk) {
  construct()
  rim($LongHem, turned(0.4cm, twice))
  hang(from=$Hips)
  settle(time=3)
}
MiddleLayer = garment($Waist, $Hips, $MiddleHem, loose=100%, fabric=$MiddleSilk, over=$LongLayer) {
  construct()
  rim($MiddleHem, turned(0.6cm, twice))
  hang(from=$Hips)
  settle(time=3)
}
OuterLayer = garment($Waist, $OuterGuide, $ShortHem, loose=100%, fabric=$OuterSilk, over=($LongLayer, $MiddleLayer)) {
  construct()
  rim($ShortHem, turned(0.6cm, twice))
  band($Waist, width=3.2cm, fabric=$OuterSilk, cut=100%)
  hang(from=$OuterGuide)
  settle(time=3)
}
```

- The three outputs are static meshes at one origin, one material slot each. The full-detail hang takes about three minutes; for a still
  display reduce each mesh with Unreal's native static mesh reduction (the example reached 60,000 triangles for all three from 165,056).
- The outer layer has its own middle ring, `OuterGuide` (a section at z 102, above the hips), and hangs from it; the other two hang from
  `$Hips`.
- `over=` names garments of the same file; a `worn()` mesh is refused as an `over=` layer. The layers are independent hangs: built as
  `[as=cloth]` outfits they do not collide with each other during play, so this recipe is for stills (renders, thumbnails, props).
- Only the outermost layer carries a waistband.

## Fit, skinning and collision are different claims

- **Fit** keeps the generated cloth outside the source body at authoring time, and accounts for the garment's other cloth and placed hard
  parts during guide and pull. It is a geometric guarantee of the built asset, not runtime collision.
- **Skinning** transfers bone influence from the body, so clothing follows animation. It does not make a hem swing (a garment's own
  `bones()` chains do, below), stop a skirt at the legs, or keep a sleeve out of an elbow in an extreme pose.
- **Collision** is runtime cloth: `hang(from=)` with `[as=cloth]`.

Hidden-body maps conceal covered skin; never use one to hide a bad silhouette, a missing opening or skin that should show.

Use this decision tree:

```text
Does the clothing need to move?
├─ no
│  └─ static result, or a rigid Shape part
└─ yes
   ├─ following bones is enough
   │  └─ skinned mesh or render-only MetaHuman outfit
   ├─ a hem or tail should swing like a game skirt
   │  └─ skinned mesh with its own bone chains: bones()
   └─ it must drape, sway or collide as fabric
      ├─ author a hanging pose during the build: settle(time=...)
      └─ simulate during animation: hang(from=$Ring) and build [as=cloth]
```

`settle(time=...)` changes the authored pose: it settles existing tied tails, or the whole garment when there is no knot. `hang(from=$Ring)`
declares the held side for `[as=cloth]`; put it below `construct()`. `[as=cloth]` needs the optional ChaosClothAsset plugin and a Physics
Asset on the body, and creates a simulated outfit when the body is a MetaHuman. `[as=outfit]` is render-only.

**Where to hold the cloth.** `hang(from=$Ring)` holds every point on the first ring's side of that ring's flat plane (or within how far the
ring bows off it) to its place on the body, and lets the rest hang; the build's own `settle()` holds the same points (with no `hang()`, it
holds the first ring). Hold where the body itself carries the cloth: on a skirt, the widest round of the seat and hips, as the shipped
SkirtFabrics example holds from `$Hips`. Held higher, the free cloth starts on a body that still slopes outward under it; held lower, more
cloth moves with the body instead of hanging. The ring may be any ring of the file: hold from a copy of the widest ring
(`Hold = ring($Hips)`) rather than adding a middle ring for it.

**How cloth hangs is its fabric's numbers, in a fabric test's own units.** Copy measured values from the research notes the fabric help
names rather than guessing: `weight=` (g/m²), `stretch=` (E100, the % a strip lengthens under 100 gf/cm, along and across), `shear=`
(shear rigidity G, N/m), `stiffness=` (the overhang-test bending length, cm, along and across) and `friction=` (kinetic). A garment that
hangs with `settle()` is refused while its fabric leaves one of these out. The build's note on the line says every value and where it
came from. Limits: on the 2.5 cm simulation the cloth bends about a fifth shorter than the fabric; an edge off the grain carries part of
the grain's spring, so the cloth shears somewhat stiffer than its G; and `[as=cloth]` takes stretch and bending at their overall value
every way, and on a MetaHuman no shear. The same skirt in silk and in denim ships in
[Examples/SkirtFabrics](../Examples/README.md#skirtfabrics-the-same-simulated-skirt-in-silk-and-in-denim).

**What an `[as=cloth]` asset is written with.** Several values have a `hang()` word that replaces them
([solver words](GARMENT-HANG-AND-CURTAINS.md#hangs-solver-words-the-game-cloth-said-in-the-recipe)).

- Self-collision is on: each point's radius is the larger of half the cloth's thickness and a fifth of the simulation's spacing (2.5 cm
  unless `hang(spacing=)` says otherwise, so 0.5 cm for thin cloth); its friction is the fabric's.
- Body collision is the larger of half the cloth's thickness and the hold ring's `expand()` (the smaller, where it gives two).
- The solver runs 8 iterations a 60 Hz step (at most 16) and 2 substeps.
- Chaos never meets a point and a triangle closer than their two radii summed (1.0 cm at 0.5 cm each), so two layers laid closer than that,
  a lap on a skirt or a turned-back fold, can pass through each other.
- The asset takes the fabric's bending and stretch; its physics note says so. A fabric with no `stiffness=` or `stretch=` gives the
  engine's own values, which the note names; on a denim A-line they stand the cloth up as a stiff bell, its hem about half again as wide as built.
- A slot holding anything but the engine's default material is kept on every rebuild, so a knit or weave look added later does not show
  until you set the slots by hand. To try a cloth setting without rebuilding, use the test Blueprint
  [below](#check-simulated-cloth-in-the-fastest-motion-it-will-wear).

A successful build or settle does not promise that every knot, cape, layer or animation is valid: check the build's warnings and the
rendered motion.

To check a separate, already-built layer, declare `OuterRobe = worn('/Game/Clothes/SM_OuterRobe')` beside the garments. Each output
reports where the new cloth passes through or lies under that mesh. `worn()` supplies a measurement only and is refused as an `over=` layer;
for fitting over another garment of the same recipe use `over=$OtherGarment`.

The hang summary says whether the garment came to rest, was still moving at the time limit, or may have come apart; the last two keep
the location and movement details.

### Walking a skinned garment

Build `[as=skeletal]` for a garment that follows the source skeleton. In the character Blueprint, play the walk clip on the `Body` skeletal
mesh and set `Body` as the leader pose component of each skinned garment that has no `bones()` (one with its own bones is attached
instead, see below). Check the walk near the character and again where the body switches detail levels; body and garments should switch
together, using the character's LODSync component when it has one.

The build reports how many full-detail garment vertices use bones absent at each lower body LOD, and the saved lower garment LODs carry
only bones the body keeps at that level, so a follower does not stretch where the body stops posing a bone.

If an unbound groom stays behind under root motion, attach its component to the `Body` head socket; for a MetaHuman use
`@attach[Parent=Body, SocketName=head]`.

### Skinned weights blend their tears by default; `skin()` tunes the transfer

Every `[as=skeletal]` output blends its weight seams. Where the weights change by more than 0.3 across one edge, the cloth within 4 cm of
that edge is solved again from either side. Write nothing for it. The build's note gives the largest change across one edge and how many
edges change by more than half, before and after (on a fitted tee: 104 edges over half become 0). Game cost is unchanged.

```gcgarment
Tee = garment($Neck, $Bust, $TopHem, loose=100%, fabric=$Jersey) {
  construct()
  skin(blend=off)      # keep the copied weights where they tear; leave the line out for the blended default
}
SK_Tee = $Tee [as=skeletal]
```

`skin()` also sets how the weights are copied from the body: `smooth=` passes and `strength=` of smoothing, `reach=` (how far a garment
point looks for skin, a share of the body's size), `facing=` (degrees, or `any`) and `layered`. Each is the engine's own transfer option
with its own range, refused by name outside it. `blend=` takes only `off`. Write `skin()` once per garment. Smoothing alone does not cure
a tear; the matching keys do: on a loose wide-sleeved top with blending off, `skin(smooth=12, strength=50%, reach=3%, facing=any,
layered)` cut the edges over half from 492 to 2.

After the transfer the build also evens the weights over the trunk (a 3 cm average that fades out toward the openings and leaves the
limbs alone), so neighbouring points under a seam no longer ride different bones and a fitted tee's front stays smooth in motion. Write
nothing for it; it applies to every skinned garment.

### A skinned garment with its own swinging bones: `bones()`

A skirt, a coat's tails or a cape built `[as=skeletal]` can carry its own swinging bone chains, as games swing them. Write one `bones()`
step in the garment's body; the garment builds as before.

```gcgarment
Skirt = garment($Waist, $Hips, $Hem, loose=100%, fabric=$Wool) {
  construct()
  hang(from=$Hips)
  bones()                                   # every value from the garment and its fabric, said in the build's note
}
SK_Skirt = $Skirt [as=skeletal]
```

Every key is optional; what is left out is derived and the build's note gives the number it used.

| key | means | default |
|---|---|---|
| `from=$Ring` / `to=$Ring` | where the chains hang from / end | `hang(from=)`'s ring / the hem |
| `round=($Ring@a, $Ring@b)` | only that part of the round carries chains (a coat's back tails) | the whole round |
| `chains=` / `joints=` or `every=8cm`, `every=(round, down)` | how many, or how far apart | 5 x the fabric's bending length, 6-20 cm |
| `dynamic=60%` or `$Profile` | how freely they move: 50 % holds the hung shape, 100 % swings free, less is stiffer (the rig's word) | 50 % |
| `decay=60%` or `$Profile` | the share of a swing lost each second | from the fabric's weight |
| `swing=35deg`, `twist=10deg` | each joint's limits | 35 (the hem joint 45), 10 |
| `gravity=100%`, `smooth=15%` | gravity on the chains; how far down the body's weights hand over to them | 100 %, 15 % |
| `collide=(pelvis, thighs, calves)` | the body parts the chains meet (or bone names) | pelvis, thighs, calves |

The build writes the garment on its own skeleton `SKEL_<name>` (the body's skeleton is never changed), its physics asset `PA_<name>` (the
body's leg capsules, or capsules fitted to the body's skin where it has no physics asset) and a post-process AnimBP `ABP_<name>`.
These are written once, when it builds: after a GraphCode update, rebuild each `bones()` garment to take up changes to its chains,
their collision or its weights.

**An opening stays open.** On a whole round, the build follows the cloth round the body every 5 cm down. When the round is open at
one place for most of its length (a cloak's front, a wrap), the chains are turned to straddle that opening, half a step either side.
Each point rides only the chains its cloth joins it to at its own height, so a waistband closed above the opening does not tie the
two sides together below it, and no link or fence crosses it. The build's note says which side it opens on. A flap sewn over a
closed round (a double-breasted lap) is not an opening; its points still ride only their own side's chains.

**Deep inner folds are made shallower.** Where a `bones()` garment's inner folds sit deeper in the thighs' reach through a walk or a
run than its chains can carry them out, the build pulls those folds outward, each in its order, so they keep their shape but sit
shallower; near the hang they move little. Only the `bones()` mesh changes: the same garment built `[as=cloth]` keeps its folds.
The build's note says how many points moved, by how much, and where.

**`bones()` or `[as=cloth]`.** `bones()` is the cheap path, for stylised and realistic games alike: its chains swing to the
values you give them. `[as=cloth]` is the opt-in for a garment that must move as its fabric does, and costs far more. A skirt wide
at its hem swings between its chains into a running leg; on one flared wool skirt walking, `bones()` left about 680 triangles a
frame through the legs and the same skirt `[as=cloth]` left 23.

**The legs and the chains meet.** The chains' top joints collide with the legs like the rest, a fence of collision-only bars runs
between neighbouring chains, and the leg and chain bodies are fitted to the skin so none overlap at rest. A raised thigh now pushes
the top band instead of passing through it. When the inner folds sit deeper in the legs' reach than their chains can carry, the build's note says so:
a deep-pleated skirt there wants `[as=cloth]` or shallower inner folds.

**Wear it attached, not as a leader-pose follower.** Add it as its own skeletal mesh component, a child of the body's mesh: its AnimBP copies
the body's pose and swings the chains. Under `SetLeaderPoseComponent` the garment draws the body's pose only and its chains stand still.
GraphCode Move's `Show on` does this for you: a garment with its own bones is left to drive itself beside the shown body.

Refused by name: `bones()` on a garment built `[as=cloth]`, `[as=outfit]` or static; no `from=` and no `hang()`; any value out of its range;
`every=` with `chains=` or `joints=`; `bones()` written twice in one garment; `except=` and `linked` (not words of `bones()`); a garment already built at that name on another skeleton (give it another name, or move the old one away).

### Check simulated cloth in the fastest motion it will wear

Live or baked is decided per clip on the `.gcmove` build line (`[bake]`); a baked clip is played by a
Blueprint you write from [ANIMATION-HAIR-AND-CLOTH.md "Play a baked clip"](ANIMATION-HAIR-AND-CLOTH.md#play-a-baked-clip). Either way,
check the cloth in the motion that pushes it hardest — a jump, a landing, a spin — not only at rest.

- **Render the motion as a sequence from a fixed camera** (`simulate:true`, `at`/`to`/`count`, the
  camera anchored on the body so it does not follow the jump). A skirt in a standing jump looks right when it hangs long and narrow under
  the push, springs out at take-off, opens into a bell as the body falls, drops past its rest length on landing and swings back; in a
  crouch it lies on the thighs with the knees coming out under the hem.
- **Judge whether a limb went through the cloth from a section, not from a low view.** Cloth lying on
  raised thighs, seen from low in front, shows its inside and the thighs below it, and reads exactly
  like thighs that came through. Cut through the limb and look from the side with an orthographic
  camera: `cut:"x=<the thigh's x>"`, `camera:{anchor:{component:"Body", bone:"pelvis", radius:60},
  azimuth:<a side view>, projection:"orthographic"}`. Everything between the camera and the plane is
  removed, so the camera belongs on the side you want cut away; a picture that comes back uncut or
  empty is the other side, so turn the azimuth by 180. The cloth on top of the thigh is right; the cloth
  behind it is a pass-through.
- **Leave Chaos's inertia default.** The cloth feels 75% of the body's own motion (`LinearVelocityScale`, `AngularVelocityScale` 0.75);
  100% changed a skirt's length by about 1 cm in a 36 cm jump.
- **Try a cloth setting without rebuilding** by setting it at BeginPlay in a small test Blueprint:
  `ChaosClothComponent:GetClothOutfitInteractor` (a call with an execution pin), then
  `ChaosClothAssetInteractor:SetFloatPropertyValue` / `SetVectorPropertyValue` / `SetIntPropertyValue`
  with the property's name (`LinearVelocityScale`, `UseCCD`, ...). It changes only a property the cloth
  asset already carries. Render it beside the unchanged one at the same moments.
- **Keep a setting that worked in the garment** with `chaos=` on its first `hang()` line, in Unreal's own
  property names and values: `hang(from=$Hips, chaos=(UseCCD=true, Drag=(0.05, 0.2)))`, a pair being a
  weighted (low, high). A setting a `hang()` word already writes (`iterations=` and `NumIterations`) is
  refused as said twice; ask the installed help for the words and the value forms.
- **Standing up from a deep crouch, a skirt's front lies between the thighs for a moment** and reads like culottes, then falls free as the
  legs straighten, as a real skirt does. Judge it over the half second after the character stands; cloth still caught after that is a fault.

For an `[as=cloth]` result, disabling simulation does not turn a cloth
asset back into a plain skinned mesh. It can remove the CPU simulation tick, while cloth render data,
shader work and memory remain. A genuinely free non-cloth tier needs an exported result with no cloth
data, followed by visual and motion validation. Measure the real target scenario before assigning a
performance number.

## Materials, UVs and visible stitching

Generated cloth has a UV0 layout that includes authored fullness, and Shape parts keep their own UVs. Check scale, orientation, seams and
every material slot on the generated asset. A checker material is a diagnostic, not a fabric.

The look words (`knit=`, `weave=`, `gauge=`, `colour=`) are in [Make it look like cloth](#make-it-look-like-cloth); the installed `fabric`
help lists them with the fabric's other settings. A garment with no `material=` wears `M_GcFabric`, a matte cloth material.

- The build writes the tiling normal map beside the asset (`<asset>_Weave_<Fabric>_Face`, with `_Back` where a jersey's inside has its own
  purl; a woven also writes `<asset>_WeaveMask_<Fabric>_Face`) and sets it, with the colour, on `<asset>_Look_<Fabric>_Outside` or
  `_Inside`, the material instance each slot of that fabric wears.
- A knit's tile is 2 cm; a woven's holds whole repeats of its weave.
- Refused: a knit or weave with no gauge, or a gauge with no knit or weave (the loops would have no size).
- A fabric that says none of these words wears the plain grey fabric. Heathered yarn, prints and an albedo are not drawn.

Check appearance as its own deliverable:

- keep fabric sources and licences;
- check texture density and weave scale on the body, not in a thumbnail;
- look at normal and roughness response under directional light;
- check both faces, rims and openings on a thick garment;
- confirm a manual material assignment survives a recipe rebuild before calling it durable.

The [content guide](CONTENT.md) covers import, provenance and material-source checks.

## Verify the garment as a garment

A successful apply proves only that an asset was built. Use several passes.

### Source and ownership

- The `.gcgarment` and every referenced `.gcshape` are saved and tracked.
- The body path and reference pose are recorded.
- The generated result reports the expected source and body provenance.
- Rebuilding from the same sources is deterministic, and a source change marks the result stale.

### Rest fit

- Inspect front, back, both sides, above and below, plus close-ups at openings and overlaps.
- Check silhouette, clearance, thickness, normals, UVs, material slots and every opening.
- Look specifically at neck, armpits, crotch, waist overlap, cuffs and hem.
- Render the body and garment together, and isolate each when the source of an intersection is
  unclear.

### Motion

- Test neutral idle, walk, run and the project's representative range of motion.
- Check ordinary poses first, then the known extremes. Record any accepted extreme-pose allowance;
  do not silently generalize it to normal movement.
- Exercise body and facial animation together when the garment reaches the neck, head or accessories.
- Check every supported detail level, because simplified geometry and reduced bones can introduce a
  failure that the closest view does not have.

### Character presentation

- Verify the wardrobe item on the source MetaHuman and, for an outfit, on another compatible body.
- Inspect covered-body masks in both preview and the assembled result. Confirm that skin intended to
  stay visible was not removed.
- Test hair, brows, other garments and accessories at the same time. A clean shirt alone does not
  prove a coat, belt or hairstyle leaves it unobstructed.

### Render evidence

Use lit and diagnostic views for different questions. An unlit black pixel can be a real dark
surface, not a hole; compare the same camera in a lit view before reporting missing geometry. A
preview render also does not run every game-time behavior, so use runtime evidence for animation,
dynamic materials or collision claims.

### Persistence, performance and release

- Reopen the saved assets and repeat the relevant fit and motion check.
- Measure the target character count, detail level, platform and camera distance.
- Test the packaged candidate if the claim is about the shipped game.
- Keep failures and not-run checks explicit. Use the full [validation guide](VALIDATION.md).

## Know the present boundary

Garment builds clothing from body-relative rings. It is not a general tailoring suite.

```text
works
├─ body-relative rings, profiles and multi-ring garment surfaces
├─ fit, clearance, thickness, openings, added pieces, sewn-on pieces (patch), joined trouser forms
├─ cloth extension, straps between two edges, sewing, relaxing, guiding, tightening, edge kinds, press direction
├─ a waist that follows the body, expand(cm, follow)
├─ layered garments, over=, and cloth laid over a cut, extend(..., over)
├─ optional modelled Shape parts
├─ UV0 on generated cloth; fabric looks (knit, weave, gauge, colour) on M_GcFabric
├─ skinned garments, blended weight seams, skin(blend=off), lower LODs limited to the body's bones
├─ skinned garments with their own swinging bone chains, bones()
├─ build-time Chaos settle() and runtime [as=cloth] with hang() (optional plugin)
└─ static, skinned, render-only outfits and simulated cloth/outfit results

limits
├─ no bow; knots are the declared and the guided knot only
├─ nothing here is collision-free through every animation, body, layer and detail level
├─ layers hung as separate [as=cloth] outfits do not collide with each other
├─ a lap or fold laid closer than the solver's contact can pass through its neighbour
└─ no fabric word for roughness or sheen: satin's highlight and cotton's fuzz are not declarable
```

A named refusal is a boundary: do not approximate it with a nearby operation. Ask the installed help (`gc_describe kind:"garment"`) for
a word before calling it missing; if it is absent, leave the requirement explicit and report the gap.

### It looks wrong: change this

| You see | Change |
|---|---|
| a lip or gap at a bare-skin waist | the waist ring: `expand(0.4cm, follow)` |
| the waist is too tight over a tucked top | a plain `expand(2)` or more on the waist ring |
| a skirt hem stands too wide or too stiff | the fabric's `stiffness=` and `stretch=` (a fabric without them gets the engine's stiff values), or the hem ring's `expand()` |
| layers poke through each other | the outer layer's hem or middle ring, and its `over=` list |
| a lap or fold flickers when walking | lay the two layers further apart than the contact (1.0 cm), or build it static |
| skinned cloth tears at armpits or seams | leave blending on; try `skin(smooth=..., reach=..., facing=any, layered)` |
| a hem should swing but follows the body stiffly | `bones()` in the garment, built `[as=skeletal]`, worn attached |
| the chains stand still | the garment is a leader-pose follower: attach it as its own component |
| the cloth looks glossy or flat | `material=` replaced `M_GcFabric`: make yours an instance of it; add `weave=` or `knit=` with `gauge=` |
| a strap does not reach | its two places, `width=` and `tuck=` (refusals name the distance) |
| a knot is refused | the ties' edges must run within about 45 degrees of the knot's up, on opposite sides |

## Leave a cold-start handoff

For each finished or paused garment, record:

- `.gcgarment` path and generated asset paths;
- source body, skeleton or MetaHuman, plus the authoring pose;
- static, skinned, render-only outfit or simulated cloth result and why it was chosen;
- intended layers and overlap order;
- fit, clearance, thickness and fullness intent in plain language;
- referenced Shape parts and their sources;
- material sources and unresolved appearance work;
- hidden-body-mask expectations;
- simulation decision: none, build-time settle, runtime `[as=cloth]`, or external work;
- tested animations, bodies, detail levels and camera views;
- saved render/runtime evidence and exact known failures.

That record lets the next AI continue from the authored source rather than reverse-engineering a
generated mesh or mistaking a render-only outfit for simulated cloth.
