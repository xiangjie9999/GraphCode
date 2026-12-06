# Wear a clothing mesh made elsewhere (`mesh=`)

*A GraphCode guide. Read it when the clothing already exists as a mesh (a glove, a boot, a marketplace
tee) and a body should wear it. [GARMENT.md](GARMENT.md) is the entry guide; if the installed help
(`gc_describe kind:"garment"`) and this guide disagree, the help is right.*

**Goal.** Put a ready-made clothing mesh on a body without remodelling it. You point at two loops on
the clothing the way you point at loops on the body; the build matches each clothing loop onto its body
ring, stretches the clothing between them, and lays it round the body as closely as `loose=` says. The
clothing keeps its own triangles, UVs and materials. It stays fixed content: the recipe cannot lengthen
its sleeve (see [GARMENT.md](GARMENT.md#garment-mesh-and-character-are-not-synonyms); keep its source
and licence).

## What you write

```gc
gcgarment 1  mesh:/Game/__MCPTests/Garment/MeshFit/SM_FitArm  into:/Game/__MCPTests/Garment/MeshFit
Wrist = ring((43, 0, 143))
Elbow = ring((22, 0, 144))
Cuff = ring((0, 5, 2), (5, 0, 2), (0, -5, 2))
Top = ring((0, 5, 20), (5, 0, 20), (0, -5, 20))
Glove = garment($Wrist, $Elbow, mesh=(/Game/Imported/SM_Glove, $Cuff, $Top), loose=100%)
build {
  SM_Glove = $Glove
}
```

(Spelling from `GraphCodeGarmentMeshFitTests.cpp`; the numbers are that spec's body and glove.)

- `mesh:` in the header is the **body**, as for every garment. `mesh=(asset, $C, $D)` on the `garment()`
  line is the **clothing**, named once, with its two loops. Brackets, as `collision=(self, $Buckle)`.
- `$Wrist` and `$Elbow` are rings on the body, written as always (points on the skin, `expand()` for
  clearance). `$Cuff` and `$Top` are loops on the clothing: points on its **outer** surface (the inside
  of bought clothing is often missing or untidy). The first clothing loop is matched onto the garment's
  first body ring, the second onto the second, by order.
- **Palm to palm.** A ring counts round from its first point, as every ring does. Put the first point
  on the same side of the clothing loop as of its body ring (both at the front, both at the palm side),
  or the clothing goes on turned round.
- **Draw each clothing loop through three or more points, front first.** One or two points, or `level`,
  are refused: next to an opening a cut pulled tight across the gap is as short as the one round and
  finds a sliver or a tipped plane. A typed point lies on the clothing's outer surface; as on the body,
  one more than 1 cm off it is refused.
- A clothing loop only says where the clothing's loop is. Braces on it (`{ expand(0.3) }`), a copy
  (`ring($Other)`), and using the same ring on the body and on the clothing, are refused. Clearance is
  the body ring's `expand()`.
- **A band at an opening (a collar, a cuff, a hem band): draw its loop near the band's edge**, on the
  band's outer face about half a centimetre under the edge, through enough points to follow it (a
  neckline runs higher at the back than the front). What lies past a loop keeps the shape the match gave
  it at every `loose=`: drawn at the band's foot, the whole band is past the loop and stands off the neck
  at the bought shape (the imported tee's collar: 2.2 to 5.3 cm off her neck drawn at its foot, 0.65 to
  1.05 at its edge, at 0% and at 100% alike).

## How loose: `loose=`

`loose=` on a mesh garment is **0% to 100%**, a number or a `profile()` (read from the first ring, 0, to
the second, 1).

| `loose=` | What the clothing does |
|---|---|
| `100%` | Matched at its two rings and stretched between them: the clothing's own shape, where it was modelled. It can stand a few centimetres off the body. |
| `0%` | Rests on the body: its outer surface is drawn in along its own facing onto the skin, held out by its threads as woven cloth is: across a hollow it spans straight (between the breasts, the small of the back), and under a bust it falls straight to where the body meets it again; held out, it stops short of an arm hanging over it as it stops short of the body under it. Relief (seams, pockets, folds) and layers kept. |
| between | The share of that move: `40%` is 60% of the way to resting. |

The skin is the floor: no looser lay is nearer the body than the tightest, and nothing is left inside
the skin by the lay. At exactly `100%` nothing is laid, so nothing is floored either: clothing modelled
for a smaller body stands through the larger one there (the imported tee, 1.7 cm into a bust at 100%,
6 Dec). Below 100% it lies on the skin. Its looseness is measured from its own shape: where it was
modelled smaller than the body (a tee's chest against a fuller bust), or nearer the body than its threads
hold it (falling from that bust), it lies there at every `loose=` below 100% as it does at `0%`. What lies past a loop (a glove's fingers beyond the knuckles) is carried by its nearest loop at every `loose=`. Above 100%, below 0%, or a
profile that leaves 0..100% is refused ("more cloth than the mesh has").

## A sleeve matched by its own pair

An imported tee made with its arms out lets arms that hang lower pass through its sides. Give each
sleeve its own pair of loops, a garment from the **same mesh**, and add it to the body garment:

```gc
SleeveL = garment($ArmholeL, $ArmL, mesh=(/Game/.../SM_TeeClean, $TeeArmholeL, $TeeCuffL), loose=100%)
Tee = garment($Neck, $Hem, mesh=(/Game/.../SM_TeeClean, $Collar, $HemLoop), loose=100%) {
  add($SleeveL)
  add($SleeveR)
}
build {
  SM_Tee = $Tee
}
```

- The sleeve is what its armhole loop cuts off: the part ahead of the loop that the rest of the
  clothing cannot reach along the mesh without crossing it. A shell of its own, such as a sleeve's hem
  band, goes with its sleeve. **Draw the armhole loop as an upright cut just outside the seam**, not
  along a seam that leans in toward the armpit: the part is found by connection, and a loop through a
  leaning seam takes the side panel below the armpit too.
- The garment's cloth near the armhole is eased toward where the sleeve's pair lands it, so the seam
  stays closed. One mesh is built.
- The sleeve is built with the garment it is added to, never on its own.
- **Lay the ring at the sleeve's end at the slant the hem has on its sleeve.** A bought sleeve's hem is
  often cut on a slant (the imported tee's: 15 degrees off its sleeve's axis, lower under the arm). The
  band past the cuff loop is turned as its ring is, so a ring square to the arm leaves the band leaning
  on her, its underside showing below its front edge. Put the ring's points on the arm at the hem's
  slant, the under-arm point lower.

## Through a middle ring (a knee, an elbow), and a part on a part

A garment can pass through middle rings on the body, as a cloth garment does. Point at one loop on the
clothing for each ring, in the same order. Bought trousers, the waistband by the garment's own pair and
each leg added through its knee:

```gc
LegL = garment($ThighL, $KneeL, $AnkleL, mesh=(/Game/.../SM_PantsClean, $TrouserThighL, $TrouserKneeL, $TrouserHemL), loose=0%)
LegR = garment($ThighR, $KneeR, $AnkleR, mesh=(/Game/.../SM_PantsClean, $TrouserThighR, $TrouserKneeR, $TrouserHemR), loose=0%)
Pants = garment($Waist, $Seat, mesh=(/Game/.../SM_PantsClean, $TrouserWaist, $TrouserSeat), loose=0%) {
  add($LegL)
  add($LegR)
}
```

(The whole file: `PantsOnMetaHuman.gcgarment` beside the tee's fixtures.)

- **Each two neighbouring loops are a section**, matched by its own pair: the thigh-to-knee section lands
  on her thigh, the knee-to-hem section on her shin. A limb bent at a middle ring is followed there;
  between two loops the clothing keeps its own shape. A section is what its first loop parts off, as a
  sleeve is: a hem band past the last loop goes with the last section.
- One loop more or fewer than the garment's rings is refused, naming both counts.
- **`loose@N=`** gives section N its own percent, numbered from 1: `loose=0%, loose@2=40%` lays the
  thigh on her and leaves the shin looser. A profile for one section, or a `loose=` profile across
  middle rings, is refused for now (write a percent).
- **A part on a part:** an added garment can add its own (a glove's finger on a hand that is itself
  added to a sleeve). A garment added inside itself is refused.
- **Trousers.** Draw the garment's second loop (the seat) above the crotch seam, where the clothing is
  still one tube, and each leg's first loop below the crotch, where the legs are apart. Order each leg's
  loop points the same way round as its rings on her, front first.
- **Clean the bought mesh in a `.gcshape` first** (shoes, a lid across the waist): write
  `[pivot=(0,0,0)]` on its build line so the clean mesh keeps the bought frame and your loop points can be
  read off the bought mesh itself; the default (`pivot=base`) recentres it, and every loop misses.

## What it will not do yet (refused by name)

The parse refuses these when the file is read, naming the line and what to write instead.

- **A `profile()` for one section** (`loose@2=$Fade`) or a `loose=` profile across middle rings: write a
  percent for each section (`loose=0%, loose@2=40%`).
- **`fabric=`, `over=`, `collision=`, `thickness=`, `settle()`**: settling, layering and cloth on a
  matched mesh are M4. The body of a `mesh=` garment holds only `add($Sleeve)` lines: no `cut()`,
  `band()`, `sew()`, `construct()`.
- **`clearance=`**: its clearance is its body rings' `expand()`, blended between them as it is laid.
- **`[as=...]` on a build line**: a matched mesh is built as a static mesh for now.
- **A garment made from cloth in the same file**: put it in a file of its own.
- A sleeve whose armhole loop does not part it from the rest (the rest reaches its cuff loop); a
  sleeve that takes in another pair's loop; two sleeves on the same points; a sleeve from another mesh,
  added twice, added by two garments, added inside itself, or built on its own; one loop more or fewer
  on the clothing than rings on the body; anything but `add($Sleeve)` in a matched garment's body.
- The clothing must be a static or a skeletal mesh with triangles.

## What to check on the render

- Each clothing loop lands on its body ring all round (the build's notes give each oval's sides before
  and after).
- No point of the clothing inside the skin; the collar on the neck; relief kept; UVs unchanged
  (a UV checker texture shows tearing).
- At `loose=100%` an imported tee folds through itself under the arms where a turned-down sleeve meets
  the side panel: nothing in a match keeps cloth off cloth (settling, M4). Look under the arms.
- Folds shade as the clothing mesh shades them. A bought mesh cleaned up first in a `.gcshape` (its
  mannequin cut away, say) is shaded by that file's `shade:`, 40 degrees unless written: every fold
  steeper than that shades hard, a knife-edged zigzag across a modelled tee's folds at every `loose=`.
  Cloth has no hard edges: write `shade:180` in that file's header.
