# Armour: the worked template, plates and motion

*Moved verbatim from [GARMENT.md](GARMENT.md) on 2026-12-17, when that guide passed 800 lines. Read [Armour is a garment](GARMENT.md#armour-is-a-garment) there first: its layer plan comes before this template. Ask `gc_describe` for the grammar.*

## An armour template: gambeson, cuirass, pauldron and rivets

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

## Parts across the whole garment: Shape's array words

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

## Plates that take the shape of the cloth under them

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

## The cloth under a plate goes with it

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

## What Garment and Shape cannot do for armour yet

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

## Test armour in motion

Build `[as=skeletal]` once the static fit is right. Pose the character with the arms raised, forward
and crossed, the torso bent and twisted, and a walk, run and attack. Rigid plates must not cut into
each other or the layers under them at the shoulders, elbows, hips and knees. That is where plates
are split into lames, and where you leave the clearance. Record which extreme poses you accept.
