# Garment: cloth that hangs — fitted waists, layered skirts, game cloth, a lifted hem, curtains

*A GraphCode guide. Read it when a skirt or other cloth is hung under its own weight, when a waist
should follow the skin, when skirts are layered, when a garment is simulated in the game (`[as=cloth]`),
when a hem should be held up while the cloth hangs, or when the file is a curtain.
[GARMENT.md](GARMENT.md) is the entry guide for clothing; this guide holds one topic of it.*

Ask the tool for exact grammar: `gc_describe kind:"garment"`, then the branch you are writing. A word the
installed description does not list is not in your build. Read every note a build prints.

## Start here: a wool skirt that falls from a fitted waist

A skirt from a fitted waist to a flared hem, settled under its own weight for 3 seconds. The waist is `expand(0.4cm, follow)`:
it stands 0.4 cm off the skin all round, so the skirt fits bare skin. The numbers belong to this body
(`MH_RigProbe`); on another body take yours from `unreal_gc_render`.

```gcgarment
gcgarment 1  mesh:/Game/__MCPTests/Human/MH_RigProbe  into:/Game/GraphCodeExamples/Garment/WoolSkirt

build {
  SM_WoolSkirt = $Skirt
}

Wool = fabric(weight=400, thickness=1.5mm, stretch=(2.96%, 4.68%), shear=40.69, stiffness=(2.4, 2.0), friction=0.6)

Waist = ring((0, 12.8, 110.2), (-1, -4.8, 110.1)) { expand(0.4cm, follow) }
Hips = ring((0.034, 13.268, 92.301), (8.066, -10.624, 90.959), (-8.150, -10.587, 90.959)) { expand(1.5) }
HipsRound = ring((0.034, 13.268, 92.301), (0.043, -8.795, 90.763)) { circular() }
Hem = ring($HipsRound) {
  move((0, 0, -40))
  expand(28)
}

Skirt = garment($Waist, $Hips, $Hem, loose=100%, fabric=$Wool) {
  construct()
  settle(time=3)
}
```

1. **Write** the file. A `.gcgarment` is a whole program: apply it whole.
2. **Build** it: `unreal_gc_apply create:true`. A hang takes minutes; `wait:0` and collect with
   `unreal_info include:["tasks"]`. Read the notes.
3. **See** it: `unreal_gc_render`, front, side and back.
4. **Change one thing**: `expand(2)` instead of `expand(0.4cm, follow)` for a waist that leaves room for a
   tucked top, or `move((0, 0, -30))` for a shorter hem. Rebuild, render again.

## A waist that follows the body: `expand(cm, follow)`

`Waist = ring(p1, p2) { expand(0.4cm, follow) }` stands the ring `cm` off the skin at every station round
the section, instead of one even offset that bridges the hollows of the waist. Use it for a skirt or
trousers worn on bare skin; a plain `expand(2)` leaves 2 cm of ease all round for a tucked top. About
0.4 cm is the ease of a fitted waistband (an inch of circumference ease, divided by 2π).

| You want | Write |
|---|---|
| a waist that hugs the skin | `{ expand(0.4cm, follow) }` |
| a waist with room for a tucked top | `{ expand(2) }` |


Rules: one scalar clearance of at least 0.1 cm; a ring found on the body through one or two points, with
`smooth=` 0% or not written; `expand(cm, follow)` is the ring's only size or shape instruction (`rotate`
may accompany it; to move or shift it, copy the measured ring with `ring($Waist)`). Refused by name: a
floating ring, an `expand` below 0.1 cm, a directional `expand((up, side))`, a ring of more than two
points, `smooth=` above 0, any other size or shape instruction beside it.

After a hang the build measures each hung opening's gap to the skin and warns where it stands off by more
than the ring's ease plus 0.7 cm; on a `circular()` ring the warning names `circular()`, which bridges
hollows. A garment with `over=` skips the measure (the cloth under it is unavailable).

## `hang()`'s solver words: the game cloth, said in the recipe

`hang(from=$Ring)` says where an `[as=cloth]` garment is held ([where to hold the
cloth](GARMENT.md#fit-skinning-and-collision-are-different-claims)). It also takes the words of the cloth's
solver. They set the simulated asset the game plays, not the build's own `settle()`. A word you leave out
keeps the value the build or the engine chose; the build prints one line saying what your words set.

```gcgarment
# Every word at once.
  hang(from=$Hips, damping=5%, local_damping=30%, iterations=12, substeps=4, ccd, self=0.6cm, repair)
```

| Word | Takes | Left out | Refused |
|---|---|---|---|
| `damping=` | a percent, 0% to 100%: how fast the whole cloth's motion dies | the engine's 1% | not a percent (`damping=0.05`), or outside 0 to 100% |
| `local_damping=` | a percent, 0% to 100%: how strongly each point's motion is pulled toward the whole cloth's | the engine's 0% | as `damping=` |
| `iterations=` | a whole number, 1 to 100: solver passes a 60 Hz step; the cap on a frame is twice it, at most 100 | the build's 8, cap 16 | outside 1 to 100, or not whole |
| `substeps=` | a whole number, 1 to 100: steps a frame, each finding contacts again | the build's 2 | as `iterations=` |
| `ccd` | a word alone: each point is swept against the body, so fast motion cannot pass through it | off | `ccd=...` |
| `self=` | a length above 0, up to 1000 cm: how far the cloth keeps from itself round each point; or `self=off`, the cloth never meets itself | the larger of half the cloth's thickness and a fifth of the spacing | 0 or less, over 1000 cm, or no value |
| `repair` | a word alone: cloth that has passed through itself is put back | off | `repair=...`; `repair` with `self=off` |
| `spacing=` | a length, 1 cm to 2.5 cm: about how far apart the simulated points are | 2.5 cm with a `gcgarment 1` header. A `gcgarment 2` header chooses from the authored fabric. | outside 1 to 2.5 cm |

A word said twice is refused ("the cloth runs with one"). A misspelt word is named with the list `hang()`
reads. `hang()` without `from=` is refused.

**`spacing=` and the edge you draw.** Each drawn point is carried by one simulated triangle, so a drawn
edge bends where one triangle hands over to the next, roughly every 1.25 cm with `spacing=1.25cm`.
Halving spacing costs roughly four times as many points. In version 2 the build starts from the shorter
authored bending length and coarsens toward 2.5 cm when the simulation exceeds 6,600 points. An explicit
spacing always takes precedence. Read the build's spacing line for what chose it, whether the cap acted,
the points at each detail level, and the estimated cloth time.

```gcgarment
  hang(from=$Hips, spacing=1.25cm)
```

## Movement limits across the garment

`hang(from=$Waist, release=8cm)` eases from the hold into free cloth over 8 cm. A scalar
`drift=0.5cm` lets the held cloth move within that radius and keeps a fixed attachment row.
The attachment and movement limits apply to both the three-dimensional settle and the game cloth. A radius above zero is measured from where the cloth hangs, in both, so it never holds cloth up: only `0cm` holds cloth where it is laid. The build's settle note counts the held, limited and free points.

A named `drift=($Waist=0cm, $Hips=1cm, $Hem=40cm)` sets the radius in centimetres at the
garment's own rings. A place such as `$Hips@0.5=2cm` gives a local value around its ring.
The radius blends between stops. Cloth beyond the last named ring is free. A centimetre
`profile()` can supply the values over the whole garment through `drift=$Profile`.
Write a painted map on the first `hang()` line. The map supplies the release curve.

A later `hang()` line holds the cloth at more places: `hang(at=($Cuff_L, $Cuff_R), release=4cm)`
holds both cuffs, and the wide sleeves swing between the shoulders and the cuffs. A ring that is
one of the garment's open edges, such as a cuff or a hem, holds that edge where the hang left it.
Any other ring holds a band of cloth round it. A later line takes only `at=`, `release=` and
`drift=`; the first line keeps `from=` and the cloth's own words. Each point takes the tightest of
every hold, in the build's settle and in the game cloth alike.

A small painted radius at the hips can trap a crossing because the cloth has too little room to
move clear of the skin. The test skirt with a 1 cm hip radius showed skin through the back at rest.
Leave the hips free by ending the named map above them unless the body collider fits that area.

## Layered fit and live collisions

At build time, `garment(..., over=$Top)` gives the skirt room over the top and orders the hang. In play,
each `[as=cloth]` output has its own simulation: its Physics Asset supplies body collision and `self=`
controls contact inside that cloth. Two clothes built on separate lines can still pass through each other.
For each live output that declares `over=`, the build notes name the other garments.

### A three-layer flared skirt

Three skirts share one waist; each layer is its own garment and its own static mesh at the same origin.
The longest layer is a light lining, the middle and outer layers a silk georgette, and the shortest layer
carries the only visible waistband. `over=` names the layers beneath; a shorter layer's hem flares further.

```gcgarment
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

`build { SM_Lining = $LongLayer  SM_Middle = $MiddleLayer  SM_Outer = $OuterLayer }` names the three
meshes. The rings, on the body of the first example:

```gcgarment
Waist = ring((0, 12.8, 110.2), (-1, -4.8, 110.1)) { expand(2) }
Hips = ring((0.034, 13.268, 92.301), (8.066, -10.624, 90.959), (-8.150, -10.587, 90.959)) { expand(1.5) }
HipsRound = ring((0.034, 13.268, 92.301), (0.043, -8.795, 90.763)) { circular() }
OuterGuide = ring((0, 14.202, 102), (-9.825, 11.225, 102), (-15.391, 1.4, 102), (-8.067, -6.667, 102), (0, -6.798, 102), (8.066, -6.666, 102), (15.386, 1.4, 102), (9.824, 11.224, 102)) { expand(1.5) }
```

Each silk is a `fabric()` with the numbers a hang needs, for example the georgette:
`fabric(weight=51.67, thickness=0.20mm, stretch=(2.067%, 8.267%), shear=7.24, stiffness=(1.633, 1.500), friction=0.20, weave=plain, gauge=(49.7, 42.1), fibre=silk, colour=#795062)`.
The full-detail hang takes about three minutes; for stills, reduce LOD0 with Unreal's native static mesh
reduction (one material slot per layer stays).

## A skirt for walking

An A-line skirt over a fitted top whose hem ends at the waist. `hang(from=$Hips)` holds the cloth from the
waist through the hips and leaves the flare free to swing. The top follows its skeleton; the skirt
simulates under the same character and collides with its Physics Asset.

```gcgarment
  hang(from=$Hips, iterations=12, substeps=4, ccd, self=0.6cm, repair, spacing=2cm)
```

- `ccd` sweeps the cloth against the body between steps; check feet, shins and knees through the stride.
- `substeps=4` refreshes contacts four times a frame; `iterations=12` gives the solver more passes. Both cost
  simulation time.
- `self=0.6cm` keeps nearby folds apart; `repair` puts self-crossed cloth back.
- `spacing=2cm` gives the moving edge more resolution than 2.5 cm, at more points.

To check it: play `A_HumanWalkTravel` on `Body`, anchor a camera to the pelvis, and render a stride with
`simulate:true` and `physics:true`. The hem swings with the step and bunches briefly behind the legs; check
that moment and the waist fit.

## A tee pulled up a little, with creases

The hang lets a garment fall under its own weight. To hold part of it up while it falls, `settle()` takes
a hand, and a hand can be a whole ring: the hem taken up to a ring you place and kept there, the spare
cloth gathering into creases above it by itself. (A hand that takes one place along a side of a cut is the
older form in the [entry guide](GARMENT.md#plan-the-layers-from-the-skin-out).)

The ring, declared with the file's other rings: a level ring about 4 cm above the tee's hem (at 90.5):

```gcgarment
HemUp = ring((0.000, 10.156, 94.5), level) {
  expand(0.259)
}
```

and, last in the tee's garment block, the guide:

```gcgarment
  settle() { guide($Hem, $HemUp) }   # the hem taken up to HemUp while it hangs, and held there to the end
```

Each held point of `$Hem` is driven to its own fraction round `$HemUp` (`@0` to `@0`: a twist is never
corrected, so give both rings their first points at the same place) and stays there. Held are the points
the simulated copy keeps, about one every 2 cm; the row between them is free and the garment's own hold at
the neck stays. It moves cloth; it does not tighten it (that is `pull`). The folds above the hem are made
by the hang, not drawn.

- *More or less lift:* change the height in the ring's one point (`94.5`). Take its other numbers from the
  body at that height (`unreal_gc_render` reads it), keep the point on the skin, and keep `level`.
- *Stood off the skin:* `expand(0.259)` is the contact the hang prints for this tee ("start within its
  0.259 cm contact off the body"); copy the number your build prints.
- *Which rings:* both are rings the file declares (`$Hem` the tee's last ring, `$HemUp` the ring above).

Refused by name: a whole ring outside `settle() { }`; an unknown ring or place; a place that is a
`constraint()`, a line, or `$Place@u` (no place along a whole ring, so a lift at a few points,
`guide($Hem@0.1, $HemUp@0.1)`, is refused); a name the garment makes below the guide.

The hem is held all round on a ring about 9% shorter than the hem, so the extra cloth piles into the hem as
a crushed band rather than a few soft folds. Use it for a tee pulled up and bunched, not for a hem gathered
at a few places.

## A curtain

A curtain is its own kind of file: a `.gcgarment` whose header's `mesh:` is the **room** (a static mesh
holding the pole, the wall and the floor), and whose body holds only fabrics, tracks, panels and `build`
lines. It builds one static mesh a panel. The cloth hangs fresh in a Chaos run against the room; the folds
are the hang's, none drawn.

```gcgarment
# A small curtain on hooks.
Linen = fabric(weight=239, thickness=0.77mm, stretch=(2.8%, 6.5%), shear=29, stiffness=(2.68, 2.10), friction=0.49)

Pole = track((-20, 16, 263.4), (20, 16, 263.4))   # a 40 cm stretch of the pole, centred

Small = panel(width=80, drop=60, fabric=$Linen) {
  heading(hooks, on=$Pole, every=10cm)
  settle(time=4, slide=2)
}

build {
  SM_CurtainHooks = $Small
}
```

Steps: write it with a room mesh in the header, `unreal_gc_apply create:true`,
`unreal_gc_render`, then change `every=` or `width=` and rebuild.

| Word | What it says | Refused |
|---|---|---|
| `Pole = track((x, y, z), (x, y, z))` | the pole, two points typed on the room, in the room mesh's own centimetres | not two points; the same place twice; any body; `@sharp`; a track through more than two points |
| `Left = panel(width=250, drop=230, fabric=$Linen) { }` | a flat cut of that width and length from top to hem | a missing `width=`, `drop=` or `fabric=`; 0 or less; a fabric the file does not declare |
| `heading(hooks, on=$Pole, every=12.5cm)` | one hook every 12.5 cm along the pole, the cloth between free | no `on=`; neither `every=` nor `hooks=`; both; a second heading in a panel |
| `hooks=11` in place of `every=` | the count of hooks, 2 or more | under 2 |
| `settle(time=6, slide=2)` | how the curtain is hung, below | any other word; a second `settle()` |
| `$Left.Top`, `.Hem`, `.Left`, `.Right` | the panel's four edges, as seen from the room | any other edge word |

The heading works out and the note prints: the stretch (the pole's length); **fullness**, the cut's
`width=` over the stretch (under 1 is refused, "the cloth cannot reach both ends"); the hooks, a whole
number of pitches apart (an `every=` that does not divide the stretch builds the nearest whole number and
the note says so); a pitch under 5 cm is refused.

**How it hangs.** Three runs, each up to `time=` seconds: the cloth hangs flat from its hooks, the hooks
are drawn along the pole to their places, the cloth settles. `time=` is more than 0 and at most 10 (6
unwritten); `slide=` is the seconds the hooks take (`slide=2` or `slide=2s`) or their speed
(`slide=15cm/s`); 15 cm/s unwritten. With no `settle()` the curtain hangs on those defaults. `settle(off)`
lays it flat, runs no Chaos and takes nothing else. A dry run builds nothing and says "not hung: a dry run
of a panel runs no Chaos".

**What a hang needs.** The panel's fabric states `weight=`, `thickness=`, `stretch=`, `shear=`,
`stiffness=` and `friction=` (the missing ones are named); `settle(off)` reads none. A hang that does not
finish inside 300 seconds is refused ("did not hang within the 300 s a curtain build may take"): mesh it
coarser, cut it smaller, or give it less `time=`.

**A crease across the drop.** Draw a line straight across the panel and press it:

```gcgarment
# A pressed ridge at 76 cm.
Linen = fabric(weight=239, thickness=0.77mm, stretch=(2.8%, 6.5%), shear=29, stiffness=(2.68, 2.10), friction=0.49, crease=86)

Pole = track((-62.5, 16, 263.4), (62.5, 16, 263.4))   # the pole's 125 cm stretch, typed on the set

Left = panel(width=250, drop=230, fabric=$Linen) {
  heading(hooks, on=$Pole, every=12.5cm)
  Pack1 = line($Left.Left@76cm, $Left.Right@76cm)
  press($Pack1)
  settle(time=3, slide=2)
}

build {
  SM_CurtainA0 = $Left
}
```

The line runs from `.Left` to `.Right` at one height (`@76cm` down from the top, or a fraction such as
`@0.33`). `crease=` is the angle a strip reopens to after a steam press, measured for your fabric (86 is a
cotton shirting's). Refused by name: a line not straight across at one height; a crease within 2.5 cm of
the top, the hem or the heading's band; a `press()` of anything but a line drawn above it in the panel; a
fabric with no `crease=`, or one under 35.

**Refused at the build:** `heading(pinch(3), ...)` (pleats are sewn before the hang: hang it on
`heading(hooks, ...)`); `wave`, eyelets, pencil and rod pocket are not words. `depth=` on a heading cuts one
row at that depth and the band is not stiffened; a heading's `fabric=` is read and not built, and the note
says so. `rim($Left.Hem, ...)` is read and the cut hangs raw at the hem. A panel built `[as=cloth]` for the
game, and any ring or garment in the same file, are refused.

## It looks wrong: change this

| You see | Change |
|---|---|
| a gap between waist and skin | `expand(0.4cm, follow)` on the waist ring instead of `expand(2)` |
| the waist is tight over a tucked top | `expand(2)` (or more) instead of `follow` |
| the hem passes through legs when walking | add `ccd`, raise `substeps=` and `iterations=` |
| folds pass through themselves | add `repair`; set `self=` to 0.6cm |
| the free hem looks angular | `spacing=1.25cm` (about four times the points) |
| the cloth swings too long after a move | raise `damping=` |
| a layer pokes through the one under it | name the layers under it with `over=` |
| a lifted hem bunches into a band | use a smaller lift (a lower `HemUp`) |
| a curtain build is refused for time | lower `time=`, or cut the panel smaller |
