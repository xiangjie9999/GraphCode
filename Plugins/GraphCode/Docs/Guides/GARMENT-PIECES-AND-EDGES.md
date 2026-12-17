# Garment: straps, sewn-on pieces, edge finishes and presses

*A GraphCode guide. Read it when a `.gcgarment` needs a strap or tie between two edges, a pocket, belt
loop or label as its own piece of cloth, a drawn cut or seam, a wrap front, a finished edge, a pressed
seam, or a woven fabric look. [GARMENT.md](GARMENT.md) is the entry guide for clothing; this guide holds
one topic of it.*

Ask the tool for exact grammar: `gc_describe kind:"garment"`, then the branch you are writing. A word the
installed description does not list is not in your build. Read every note a build prints.

## Start here: a slip with two straps

A strapless top with a strap over each shoulder, sewn into the top edge at both ends. The numbers belong
to this body (`MH_RigProbe`); on another body take yours from `unreal_gc_render`.

```gcgarment
gcgarment 1  mesh:/Game/__MCPTests/Human/MH_RigProbe  into:/Game/GraphCodeExamples/Garment/Slip

build {
  SM_Slip = $Slip
}

Jersey = fabric(weight=144.9, thickness=0.68mm, stretch=(20.75%, 20.75%), shear=20.30, stiffness=(1.16, 1.04), friction=1.92)

Top = ring((0.0, -8.46, 131.08), (-14.352, -7.137, 129.3), (-15.521, -1.369, 127.4), (-14.352, 3.840, 129.3), (0.0, 9.09, 130.84),
           (14.448, 3.655, 129.3), (15.521, -1.369, 127.4), (14.448, -7.068, 129.3)) {
  expand(0.3)
}
Waist = ring((0.031, -9.55, 98.337), (-15.292, -2.120, 99.078), (0.022, 14.107, 97.631), (15.298, -2.120, 99.078)) {
  expand(0.3)
}

Slip = garment($Top, $Waist, loose=0%, fabric=$Jersey) {
  construct()
  relax(1)
  StrapR = extend($Top@0.372, to=$Top@0.121, width=0.4cm)
  StrapL = extend($Top@0.629, to=$Top@0.879, width=0.4cm)
}
```

1. **Write** the file. A `.gcgarment` is a whole program: apply it whole.
2. **Build** it: `unreal_gc_apply create:true`. The note prints each strap's length, highest point and tack.
3. **See** it: `unreal_gc_render`, from the front, a side and over the shoulder.
4. **Change one thing**: `tuck=1.5cm` on a strap, or `width=0.8cm`, rebuild, render again.

## A strip grown between two edge places: straps, ties, loops

`Strip = extend($Top@0.372, to=$Top@0.121, width=0.4cm)` grows a strip from a place on an open edge to a
place on an open edge (the same edge or another). It is laid over the body the shortest way on the edges'
free side (over the shoulder from a top edge, never under the arm), on the skin, its full `width=` at each
end. Each end runs `tuck=` behind its edge, down the inside of the cloth, and is tacked there; from outside
a straight strap meets the edge as a sewn slip strap does. The strip rides the cloth through the hang. Its
length is its way.

| Word | Takes | Default |
|---|---|---|
| `to=$Edge@u` | the far place, on an open edge; no `offset=` | required |
| `width=0.4cm` | the strip's width across | required with `to=` |
| `tuck=1.5cm` | how far each end runs behind its edge, above 0 | 1.2 cm |
| `fabric=$F` | the strip's own cloth | the garment's |

| You want | Write |
|---|---|
| a thin strap, front edge to back edge over the shoulder | `StrapR = extend($Top@0.372, to=$Top@0.121, width=0.4cm)` |
| its end deeper behind the edge | `... width=0.4cm, tuck=1.5cm)` |
| square strap edges | `rim($StrapR, falloff=0cm)` below it |

`rim($Strip, ...)` finishes all the strip's edges.

Refused by name: `to=` without `width=` and the reverse; `tuck=` without `to=`; a length or fullness,
`over`, `gap=`, `turn=` or `layers=` with `to=`; a place on no open edge of the garment (a side of a cut is refused); two places closer than twice the width; a tuck longer than the cloth below the edge; a way
through the garment's own cloth; `rim($Strip, ..., ply)`; a garment drafted flat.
## A piece of cloth sewn on: `patch()`

A `patch()` is a **separate piece of cloth**, cut to an outline and laid on the garment's cloth, sewn down
along its sides: a pocket, label, belt loop, knee patch. Write it below `construct()`, after the sides that
close it are drawn as `line()`s (three or more, each named once, in order round the outline). The pocket's
mouth is its `open=` side; every other side is turned under and sewn.

```gcgarment
# A pocket on a tube: five sides drawn as lines, then the piece. $Back is a line drawn down the back.
EdgeR1 = line($Back@6.78cm offset=-4.05cm, $Back@6.78cm offset=-19.83cm)
EdgeR2 = line($Back@6.78cm offset=-19.83cm, $Back@19.38cm offset=-19.04cm)
EdgeR3 = line($Back@19.38cm offset=-19.04cm, $Back@20.64cm offset=-11.94cm)
EdgeR4 = line($Back@20.64cm offset=-11.94cm, $Back@19.38cm offset=-4.84cm)
EdgeR5 = line($Back@19.38cm offset=-4.84cm, $Back@6.78cm offset=-4.05cm)
PocketR = patch($EdgeR1, $EdgeR2, $EdgeR3, $EdgeR4, $EdgeR5, open=$EdgeR1, turn=1cm, hem=1.27cm)
```

| Word | What it does |
|---|---|
| `open=$Side` | the side left unsewn; once per open side; at least one side stays sewn |
| `turn=1cm` | how far the sewn edges are turned under; required, no default (about 1 cm for a pocket) |
| `hem=2cm`, `hem=(1.27cm, once)` | depth and count of the open side's turn; unwritten: twice, as deep as `turn=` |
| `fabric=$Denim` | the piece's own cloth; unwritten, the cloth under it |
| `ply` | the piece hangs as its own cloth, tied to the cloth under it at the needle holes of the stitch rows you write over it. Without `ply` it is carried by the cloth under it and never simulated |
| `turn=0`, `layers=n` | a raw piece, or a strip folded to n plies (belt loop below) |
| `ease=`, `gap=` | length in hand and clear space under the piece (below) |

Every `patch()` has its edge rounded inward: the piece is as wide as its lines say, and the round starts
one radius inside the outline.

Refused by name: fewer than three sides; a side named twice or not a `line()` drawn above the patch;
`open=` naming a non-side, or every side; no `turn=`; a turn or hem too wide for the piece; no name to the
left of the patch; a word a patch does not take (`colour=` is refused: colour is the fabric's).

### A belt loop: a raw strip folded to plies

`turn=0` cuts the piece raw: no turned allowance, its edge the cloth's cut edge, held only by the stitch
rows and tacks you write over it, so it needs `ply`. `layers=3` stacks three plies of its fabric and sews
them as one: a strip folded in three.

```gcgarment
# Loop 1 of seven: a 1 cm strip on the waistband, its four sides, the piece, its rows, the bar tacks across its ends.
BandR = line($Waist@0.245, $LoopTop@0.245)
L1Out = line($BandR@0.3cm offset=-12.13cm, $BandR@3.7cm offset=-12.13cm)
L1Top = line($BandR@3.7cm offset=-12.13cm, $BandR@3.7cm offset=-11.13cm)
L1In = line($BandR@3.7cm offset=-11.13cm, $BandR@0.3cm offset=-11.13cm)
L1Foot = line($BandR@0.3cm offset=-11.13cm, $BandR@0.3cm offset=-12.13cm)
Loop1 = patch($L1Out, $L1Top, $L1In, $L1Foot, turn=0, ply)
stitch($L1Out)
stitch($L1In)
stitch($L1Top)
stitch($L1Foot)
tack($L1Top@0.5, length=0.95cm)
tack($L1Foot@0.5, length=0.95cm)
```

Three plies: `Strap = patch($SOut, $SFoot, $SIn, $STop, turn=0, layers=3, ply)`.

- `layers=n` is the word `rim()` uses for plies at an edge; unwritten, 1.
- A row on a patch's own side (`stitch($PocketTop)`) follows that side. Its first row is 0.2 cm inward;
  `offset=0.35cm` places it 0.35 cm inward; `stitch($PocketTop, needles=2, gauge=6.4mm)` puts the second row
  0.84 cm inward. A line independent of the patch measures its offset on the garment cloth.
- `tack($L1Top@0.5, length=0.95cm)` needs the row stitched first (bar tack row in
  [GARMENT.md](GARMENT.md#plan-the-layers-from-the-skin-out)).

Refused by name: `turn=0` without `ply`; `turn=0` with `hem=`; `layers=` not a whole number of 1 or more;
`layers=` above 1 with `turn=` above 0 (a folded strip's edges are its folds: write `turn=0`).

### Length in hand: `ease=`

`ease=0.3cm` cuts a raw piece that much longer than the span between its sewn ends and lays it as an arch
of that length: a belt loop's room for the belt. The arch's height comes from the length.

```gcgarment
Strap = patch($SOut, $SFoot, $SIn, $STop, turn=0, layers=3, ply, ease=0.3cm)
```

Refused by name: `ease=` of 0 or less; `ease=` with `turn=` above 0 or without `ply`.

### Clear space under the piece: `gap=`

`gap=0.1cm` adds clear space between the piece's underside and the base cloth. The tie and stack springs at
the needle holes rest with the gap, so the hang does not pull the piece back down.

```gcgarment
Strap = patch($SOut, $SFoot, $SIn, $STop, turn=0, layers=3, ply, gap=0.1cm)
```

Refused by name: `gap=` of 0 or less (drop `gap=` for none). The needle reach grows by the largest `gap=`
in the garment, so a `ply` patch written without one also gets it; it is exact where all gaps are equal.

### A box pocket: `gusset=`

`gusset=2.5cm` gives a cargo pocket box sides. Its face stands that far off the cloth, and a wall on each
sewn side brings the face down to its sewn outline. The sewn edge lies where it would without walls; the
mouth stays open, standing off with the face. The build note gives how far the pocket stands off the
cloth, at most and at its middle.

```gcgarment
Pocket = patch($PkTop, $PkL, $PkFoot, $PkR, open=$PkTop, turn=1cm, ply, gusset=2.5cm)
```

Refused by name: `gusset=` without `ply`; with no side open, or with two or more mouths; on a flap; with
`gap=` (the walls are its stand-off), `layers=` above 1, `ease=` or `under`; walls deeper than half the
mouth's width.

### A flap: a piece sewn along one side

A `ply` patch with every side `open=` but one is a flap. It hangs from its sewn side and its free edges
lie on whatever is under them, as a cargo pocket's flap does. Cut it raw and fold it double
(`layers=2`); a heavy coating's flap is one ply (`layers=1`), since doubled coat wool stands off the coat
as a slab. The build note gives how far its free edge hangs below its sewn side.

A coat's or a jacket's pocket flap is written this way too, never grown with `extend` and turned back
with `fold`: a strip turned back stands a centimetre thick at its turn and bows off the cloth. Round its
lower corners by drawing each as a few short lines (`Examples/LongCoat`).

```gcgarment
Flap = patch($FlTop, $FlL, $FlFoot, $FlR, open=$FlL, open=$FlFoot, open=$FlR, turn=0, layers=2, ply)
stitch($FlTop, needles=2, gauge=6.4mm)
stitch($Flap, offset=0.6cm)
```

`stitch($Flap, offset=)` names the flap itself: the row round its free edge, that far inside every open
side, through the flap's own plies only.

Refused by name: a flap without `ply`; with `hem=`; with `turn=` above 0. A flap lies on the garment's
own cloth, and on a flat `patch` pocket written above it, clear of that pocket's own thickness
(`Examples/ZipJacket`: the pocket, then the flap from a line above its mouth). Drawn over a box pocket (`gusset=`) or a strip laid with `extend`, it
does not yet lie on it.

## Drawn cuts and seams

On a bodice laid as one piece, cut armhole openings before `construct()`. Below `construct()`, a drawn
seam's ends can use different fractions of the bodice's rings. `cut($Line)` gives two edges and `sew()`
joins the named pair; sew before pressing, and `press()` can use either edge's name.

```gcgarment
  Princess = line($Neck@0.1, $Waist@0.06)
  Other = cut($Princess)
  sew($Princess, $Other)
  press($Princess, 0.8cm)
```

This works on a bodice built in sections, a one-piece bodice and a strapless tube. Stitching is a separate
operation (`stitch()`).

A V-neck on a garment laid as one piece: two lines start on the neck ring and meet at the same station of
the drawn centre front.

```gcgarment
  Front = line($Neck@0, $Hem@0)
  VRight = line($Neck@0.12, $Front@0.24)
  VLeft = line($Neck@0.88, $Front@0.24)
  cut($VRight, $VLeft)
```

## Keep the cloth between two lines: `cut($A, $B, keep)`

`cut($A, $B)` takes out the cloth between two lines drawn ring to ring; `cut($A, $B, keep)` keeps that
strip and cuts the rest of the tube or panel away: a front panel, a cape, an apron panel hanging from a
band. On a tube the strip is the shorter way round between the lines.

| You want | Write |
|---|---|
| a panel or cape cut from a tube | `L = line($Top@0.70, $Hem@0.70)`, `R = line($Top@0.80, $Hem@0.80)`, then `cut($L, $R, keep)` |

Refused by name: a garment laid as one piece; lines written through several places; a garment drafted
flat. Build the panel there as a garment of its own between two rings.

## Cloth laid over a cut: `extend(..., over)` and a band that follows it

A wrap skirt: the skirt is cut open down the front, then the over-front is grown from one side of the cut
and laid round over the cloth past it. The word is a bare `over` inside `extend()`.

```gcgarment
# A wrap skirt's over-front (`Overlap = profile(0=14, 1=14)` is declared above it).
  Wrap = line($Waist@0.06, $KneeHem@0.16)   # where the under-front ends
  Under = cut($Wrap)                        # the skirt opened down it: sides $Wrap and $Under
  Over = extend($Wrap, $Overlap, over)      # grown from $Wrap, laid over the cloth past the cut, welded at its root, free below
  rim($Over, turned=1cm)                    # its free edge is finished as any edge is
```

The over-front is the garment's own cloth: its root is a weld, one ply of the garment's fabric, and the two
fronts part below the waist. It is cloth of the cut itself, where a hand-drawn lap (`Overlap = extend($Lap, 14)`, [skirt guide](GARMENT-SKIRTS.md#a-wrap-skirt)) rides
the skirt.

| Written | Result |
|---|---|
| `extend($Wrap, $Overlap, over)` | one ply, no clear space |
| `over, gap=0.1cm` | clear space under the grown cloth, more than 0 (as `patch(gap=)`) |
| `over, layers=2` | that many plies stacked |

Refused by name: `gap=` without `over`; `layers=1` (one ply is the default: drop it); a garment drafted
flat; `over` twice, `over=...`, `gap=` twice; `over, turn=` (finish the free edge with
`rim($Over, turned=1cm)`).

**A waistband that follows it.** `band($Waist, width=3.2cm, fabric=$Cotton, cut=100%, ends=$Wrap)`, written
under the over-front, runs from the under-front's top round the back and on along the over-front's top
row. `ends=` stands alone: no `over=` or `lap=` beside it.

```gcgarment
  band($Waist, width=3.2cm, fabric=$Cotton, cut=100%, ends=$Wrap)
```

Refused by name: `ply` beside `ends=` alone (its own cloth already); `ends=` naming a line no `cut()`
opened above the band; a cut with no `extend(..., over)` from one of its sides above the band (then the
band names `ends=`, `over=` and `lap=`, as a fly's does in the
[entry guide](GARMENT.md#plan-the-layers-from-the-skin-out)); `over=` or `lap=` written beside `ends=`.

### A wrap gown: the wrap runs neckline to hem

The wrap line runs from the neckline to the gown's finished hem ring. The overlap profile gives widths in
centimetres, increasing toward the hem. The neckline stays raw at the corner and both free fronts turn.

```gcgarment
Overlap = profile(0=2.5, 0.38=14, 1=24)
  Wrap = line($Neck@0.04, $Hem@0.12)
  Under = cut($Wrap)
  Over = extend($Wrap, $Overlap, over, gap=0.3cm)
  rim($Under, turned=1cm)
  rim($Over, turned=1cm)
```

## How an open edge is finished

A garment's edges are cut raw unless you say otherwise. `construct(rim=(turned=, layers=, falloff=))`
sets the whole garment and `rim($Edge, ...)` one edge: how deep the cloth is turned in, how many layers
stand there, how far across the edge the stack rounds off.

A turned or faced edge is the garment's own cloth turned to the inside: the outside does not move, so it
reads as plain cloth, not as a band. A waistband that shows is a `band()`:
[a band shows; a turned edge does not](GARMENT-SKIRTS.md#a-band-shows-a-turned-edge-does-not).

### Declare the kind of the edge

An open edge has one kind. The garment's default goes in `construct(edge=...)`, beside `rim=(...)` (each
once, either order). One edge's kind is written bare in `rim($Edge, <kind>)` and wins over the default.
With neither, the edge is raw. Everything a kind takes goes inside its own brackets.

| Kind | Write | What the build makes |
|---|---|---|
| raw | `raw` | a cut edge |
| overlocked | `overlocked`, `overlocked(0.4cm)` (thread width) | a cut edge (no thread drawn) |
| turned | `turned(2cm)`, `turned(2cm, twice)`, `turned(2cm, twice, first=6mm)` | once is 2 plies, twice is 3; `first=` is accepted and the 3 plies cover the whole depth |
| faced | `faced(6cm, $Lining)`; inside the brackets `roll=` (default 0.16 cm) and `grade=(under, upper)` (default 0.3 cm, 0.6 cm) | turned once, 2 plies of the garment's own cloth; no facing fabric, roll or grade is drawn |
| bound | `bound(1.2cm, $Tape)` | turned once, 3 plies of the garment's own cloth |
| banded | never written: derived where a `band()` joins the edge | as `band()` builds it |

Where two kinds cannot be told apart by the mesher (`turned(2cm)` and `faced(2cm, ...)` both read as 2 cm,
2 layers), the build uses the nearest plain edge and its line for the garment says so edge by edge.

`faced` and `bound` need a declared fabric and are refused without one or when the name is not a fabric.
A kind override is read only on a **real open edge** at that line: a ring the garment ends at, or an edge
made above it by a `cut()`, an `extend()` or a `patch()` mouth. A drawn line, a middle ring, something made
below, or an edge a `sew()` or `zip()` joins fully shut is refused.

The older spellings read as before: `turned=2.54cm`, `turned=(2.54cm, once)`,
`rim(..., turned=, layers=, falloff=, ply)`.

```gcgarment
# The garment's default, then one edge finished differently.
construct(edge=turned(2.54cm, twice), rim=(falloff=0.1cm))
...
rim($Low, raw)
```

```gcgarment
# A hem turned twice with a narrow first turn.
rim($Low, turned(2cm, twice, first=6mm))
```

```gcgarment
# A faced edge: the facing is its own declared fabric, declared above the garment.
Lining = fabric(weight=120, thickness=0.30mm)
...
rim($Low, faced(6cm, $Lining))
# the same edge with roll and grade written (one rim() per edge, not both):
# rim($Low, faced(6cm, $Lining, roll=0.2cm, grade=(0.4cm, 0.8cm)))
```

Refused by name: an unknown kind; `banded` written; a kind missing its depth; a depth of 0 or less; `first=`
on a hem turned once, or 0, or as deep as the hem; `once|twice` misspelt; a setting a kind does not take;
`roll=` or `grade=` as deep as the facing; two kinds in one `rim()`; a kind with `turned=`; `layers=` on
raw, overlocked, faced or bound; `roll=`, `grade=` or `first=` outside their kind's brackets; `edge=`
inside `rim()` or written twice; a kind inside `construct(rim=(...))`; two `rim()` overrides on one edge
when either writes a kind; a kind on a banded edge.

For a turned kind, `layers=` must agree with its turns: `rim($Low, turned(2cm, twice), layers=3)` reads,
`rim($Low, turned(2cm), layers=4)` is refused ("stands 2 layers"), `layers=1` is refused (2 or more).

### Rows where the machine sews them: `stitch($Edge, at=turn, ...)`

`at=turn` sews the first needle at the edge's declared turned depth: its own `rim($Edge, turned=...)`, else
the garment's `construct(rim=(turned=...))`. `inset=` moves that needle inside the turn's inner edge.
`needles=n` with `gauge=` sews parallel rows, each one gauge nearer the edge. Change the turn and the rows
follow. The build's line says where each row landed.

```gcgarment
# A tee's coverstitch: twin needle 4.8 mm apart. On a 2.54 cm turn: rows at 2.54 and 2.06 cm.
stitch($Hem, at=turn, needles=2, gauge=4.8mm, every=1.9mm)
# A jeans hem edge-stitched 2 mm inside a 1.27 cm turn: one row at 1.07 cm.
stitch($Ankle_R, at=turn, inset=2mm)
```

Refused by name: `at=` other than `turn`; `at=turn` with `offset=`; `inset=` without `at=turn`; `needles=` 2 or
more without `gauge=`; `gauge=` with one needle; an edge with no turn; an inset as deep as the turn; a
needle that would sew past the edge.

### A hem turned as real cloth: `ply` on an edge

A turned edge can be a real second ply that hangs: `rim($Cuff_L, turned(2.54cm), ply)`, the same words as
`patch(..., hem=(d, once), ply)`. It needs a fabric that states `crease=` (the fold rests at its pressed
angle) and a hem turned **once**. The build makes it as the relief of two layers.

```gcgarment
rim($Cuff_L, turned=(2.54cm, once), ply)
stitch($Cuff_L, offset=2.54cm, every=1.9mm)
stitch($Cuff_L, offset=2.06cm, every=1.9mm)
```

Refused by name: `construct(rim=(... ply))` (write the per-edge form); `twice` with `ply`; `ply` on a faced
or bound edge; a fabric with no `crease=`; a `layers=` that disagrees with the turns.

## Which way a pressed seam stands: plain and `follow=`

`press($Seam, 1cm)` folds a seam's allowance to the side its sign names and presses it there.

- A **plain press** is a seam allowance or turned hem pressed flat against the cloth's inside, the garment's
  cloth over it. On the outside the cloth stands proud by the allowance's layers: the ridge a real seam
  shows.
- A **`follow=` press** is a **facing**: a wide piece held only by its stitch row, hanging free inside, its
  stack hanging inward as far as the room to the body allows.

```gcgarment
# A plain press: the sleeve's armhole allowance pressed toward the sleeve.
press($Armhole_L, -0.635cm)
press($Armhole_R, -0.635cm)
```

A facing cut to follow its own topstitching, as the jeans' fly facing curves in with the J. Draw the stitched
rows as ordinary two-place lines above the press (a press names only lines above it), one or several in
brackets, any order; stitch them below it. The allowance's free edge lies `margin=` outside them.

```gcgarment
J1 = line($Front@0cm offset=-2.515cm, $Front@5.855cm offset=-2.515cm)
J2 = line($Front@5.855cm offset=-2.515cm, $Front@6.52cm offset=-2.48cm)
J3 = line($Front@6.52cm offset=-2.48cm, $Front@7.18cm offset=-2.35cm)
J4 = line($Front@7.18cm offset=-2.35cm, $Front@7.77cm offset=-2.04cm)
J5 = line($Front@7.77cm offset=-2.04cm, $Front@8.14cm offset=-1.50cm)
J6 = line($Front@8.14cm offset=-1.50cm, $Front@8.326cm offset=-0.761cm)
J7 = line($Front@8.326cm offset=-0.761cm, $Front@8.37cm offset=0cm)
press($FlyL, -3.195cm, follow=($J1, $J2, $J3, $J4, $J5, $J6, $J7), margin=0.68cm)
```

`follow=$J1` names one row. Write both `follow=` and `margin=`, or neither. The free edge is a true offset
of all the rows, never wider than the width: a row at the width less the margin is capped (the note names
the narrower margin); a row outside the width is refused. It rounds off over the margin where the rows meet
the pressed line. Each row must lie on the pressed side and meet the line only at its end. A gap between
rows is named in the note. On a declared seam's chain or a dart `follow=` is refused by name.

Refused by name: `follow=` without `margin=` and the reverse; `margin=` of 0 or less or as wide as the
allowance; `follow=` with a press pressed `open`; `margin=` twice; another setting (`taper=` is not one);
a `follow=` row that is no line above the press, named twice, or an empty list.

A crease down a trouser leg or sleeve is the same word with no width: `CreaseR = line(...)` then
`press($CreaseR)` (crease row in the entry guide).

## Woven fabric looks

How the look is drawn (matte `M_GcFabric`, `knit=`, `gauge=`, `colour=`) is in
[Make it look like cloth](GARMENT.md#make-it-look-like-cloth). A woven adds these words to the same
`fabric()` line; each is refused by name where it does not apply.

| Write | Means | Refused |
|---|---|---|
| `weave=plain` | over one, under one, drawn from `gauge=(ends, picks)` | without `gauge=` |
| `weave=twill(3/1, z)` | u over, w under (each 1 to 8, together 3 or more); direction `z` or `s`; 3/1 z is denim | `right` or `left`, no direction, u + w under 3, bare `weave=twill` |
| `weave=satin(5, 2)` | warp-faced satin: shafts n (5 to 16), move s sharing no factor with n | s of 1 or n - 1, or a common factor |
| `weave=basket(2/2)` | the plain rule on groups of 2 to 4 ends and picks | unequal counts, or outside 2 to 4 |
| `weave=herringbone(2/2, 8, z)` | a twill reversing every 8 ends (2 to 64), first stripe `z` or `s` | a missing part |
| `colour=(#31343A, #EAE0CE)` | a yarn-dyed woven: warp, then weft; `colour=#RRGGBB` is one colour for both | on a knit, or not two swatches |
| `yarn=(100tex, 80tex)` | warp and weft linear density; `Ne 30` also reads; one value for both | on a knit, no weave, or no unit |
| `crimp=(12%, 6%)` | warp and weft crimp | not percents, 0 or less or over 100 %, on a knit |
| `fibre=cotton` | cotton, linen, viscose, wool, silk, polyester, nylon or acrylic | another word, on a knit |

```gcgarment
# A denim: weight, thickness and the measured numbers the hang needs, then the woven words.
Denim = fabric(weight=426.7, thickness=1.10mm, stretch=(3.2%, 2.3%), shear=314, stiffness=(4.02, 2.37), friction=0.53, weave=twill(3/1, z), gauge=(26, 16), yarn=(100tex, 80tex), crimp=(12%, 6%), fibre=cotton, colour=(#31343A, #EAE0CE))
```

The build's note prints a predicted face colour beside the warp's own, and marks every fibre density, crimp
or colour that is not sourced as assumed (a crimp that cannot be derived is assumed at 10 %). A woven under
`uv(...)` is scaled as a knit is. The stitching thread's colour is not a fabric word.

## It looks wrong: change this

| You see | Change |
|---|---|
| a strap is refused "closer than twice its width" | move its two places apart or lower `width=` |
| a strap end is too short behind its edge | raise `tuck=` (default 1.2 cm) |
| a strap edge is rounded and you want it square | `rim($Strap, falloff=0cm)` below it |
| a patch is refused for `turn=` | write `turn=1cm`, or `turn=0` with `ply` and stitch rows |
| a belt loop has no room for the belt | add `ease=0.3cm` |
| the hang pulls a `ply` piece back onto the cloth | add `gap=0.1cm` |
| the wrap front sits flat on the skirt | add `over, gap=0.1cm` |
| an edge kind is refused | the line must be a real open edge above the edge's own `rim()`; see the list under the kinds |
| a facing hangs the wrong way | `follow=` hangs it inward; a plain `press` stands proud on the outside |
| a woven shows no weave | give `gauge=` from the fabric's spec; a `material=` of your own must read `WeaveNormal` and `FabricColour` |
