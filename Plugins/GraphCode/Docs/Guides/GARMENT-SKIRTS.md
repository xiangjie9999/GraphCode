# A skirt: wrap, band, ties, hem

*Moved verbatim from [GARMENT.md](GARMENT.md) on 2026-12-17, when that guide passed 800 lines. [GARMENT.md](GARMENT.md) is the entry guide and holds [Knots](GARMENT.md#knots). Ask `gc_describe` for the grammar.*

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

## A wrap skirt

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
  is written with](GARMENT.md#fit-skinning-and-collision-are-different-claims)), so a lap built this way can flicker when the character walks.
- Cloth grown from a cut's side grows straight on, without looking at the body, so an over-front grown so stands off flat and runs below the
  hem. For two free fronts, one over the other, parting below the waist, use `extend(..., over)`.

## A wrap skirt grown over the cut

Cut the skirt open down the front and grow the over-front from one side of the cut with the bare word `over`:
`Over = extend($Wrap, $Overlap, over)`. It lies over the cloth past the cut, welded at its root, free below the waist. A waistband that
follows it is `band($Waist, width=3.2cm, fabric=$Cotton, cut=100%, ends=$Wrap)`, with no `over=` or `lap=`. Spellings, the example and every
refusal are in
[GARMENT-PIECES-AND-EDGES.md](GARMENT-PIECES-AND-EDGES.md#cloth-laid-over-a-cut-extend-over-and-a-band-that-follows-it); a wrap gown
whose wrap runs from neckline to hem is in the same guide.

## A band shows; a turned edge does not

A `band()` is cloth of its own, in its own fabric and thickness, laid over the garment's edge. A turned or faced edge, `rim($Waist,
turned(3cm))` or `rim($Waist, turned=3cm)`, is the garment's own cloth turned to the inside, so from outside it reads as the plain top of
the garment. For a waistband that shows, write `band()`. With a fabric that states a stretch across (`stretch=(along, across)`) the band is
a piece grown past the edge, cut shorter by that stretch and sewn on (the rib band in the table
[above](GARMENT.md#plan-the-layers-from-the-skin-out)); with no stretch across, or a pair of widths, it is drawn onto the finished cloth over the edge.

```gcgarment
# A woven waistband. Source: Plugins/GraphCode/Docs/Examples/CargoTrousers/CargoTrousers.gcgarment, line 221.
  band($Waist, width=4.13cm, fabric=$Twill, cut=100%)
```

When a positive stitch offset walks off the cloth at its first ring, use the negative offset named in the refusal.

## A strap between two edges

`extend` with `to=` grows a thin strap, tie or loop between a place on one open edge and a place on another (or the same) edge. It is laid
over the body the shortest way on the edges' free side and sewn into both, each end running `tuck=` (unwritten 1.2 cm) behind its edge.

```gcgarment
  StrapR = extend($Top@0.372, to=$Top@0.121, width=0.4cm, tuck=1.5cm)   # a slip's strap, front edge to back edge over the shoulder
  rim($StrapR, falloff=0cm)                                                # optional: a square-edged strap
```

`to=` and `width=` come together; `fabric=` gives the strap its own cloth. Refused by name: `to=` without `width=` and the reverse, `tuck=`
without `to=`, a place on no open edge, two places closer than twice the width, a tuck longer than the cloth below its edge. Full list in
[GARMENT-PIECES-AND-EDGES.md](GARMENT-PIECES-AND-EDGES.md#a-strip-grown-between-two-edge-places-straps-ties-loops).

## A waistband that runs on into ties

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
"A knit neckband or rib band on an edge" [above](GARMENT.md#plan-the-layers-from-the-skin-out).

**Which way the ties come into the knot** (the rule a declared knot refuses by):

- Each end grows from an edge that runs within about 45 degrees of the knot's up, as the sides of a cut
  down the band do, so it comes into the knot from the side. An end grown from an edge lying across the
  up (the waist's own edge, a band's top) would come in from above or below, and is refused:
  "grows from an edge lying across '$Knot''s up".
- The two ends grow on opposite sides of the knot: "grow on the same side of '$Knot'; each end comes to
  a knot from its own side" is the refusal.
- The knot's up is `up=` on the constraint, else the world's up made square to `facing=`.
- Ends that hang down into a knot are tied the other way: two guides through the same points (the
  "Two tails tied" row [above](GARMENT.md#plan-the-layers-from-the-skin-out)).

## A narrow hem, and a top that narrows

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

## A waist that follows the body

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

## Three skirts on one waist: the three-layer flare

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
