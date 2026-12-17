# Fit, skinning and collision are different claims

*Moved verbatim from [GARMENT.md](GARMENT.md) on 2026-12-17, when that guide passed 800 lines. [GARMENT.md](GARMENT.md) is the entry guide. Ask `gc_describe` for the grammar.*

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
came from. Limits: the build's own hang, on its 2.5 cm simulation, bends about a fifth shorter than the fabric (the game cloth of an
`[as=cloth]` line bends as the fabric: its bending is written over the share the runtime solver shows); an edge off the grain carries part of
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

## Walking a skinned garment

Build `[as=skeletal]` for a garment that follows the source skeleton. In the character Blueprint, play the walk clip on the `Body` skeletal
mesh and set `Body` as the leader pose component of each skinned garment that has no `bones()` (one with its own bones is attached
instead, see below). Check the walk near the character and again where the body switches detail levels; body and garments should switch
together, using the character's LODSync component when it has one.

The build reports how many full-detail garment vertices use bones absent at each lower body LOD, and the saved lower garment LODs carry
only bones the body keeps at that level, so a follower does not stretch where the body stops posing a bone.

If an unbound groom stays behind under root motion, attach its component to the `Body` head socket; for a MetaHuman use
`@attach[Parent=Body, SocketName=head]`.

## Skinned weights blend their tears by default; `skin()` tunes the transfer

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

## A skinned garment with its own swinging bones: `bones()`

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
| `influences=8` | `[as=cloth]` only: the most bones each point of its `[bake]`ed mesh is skinned to, 1 to 8. 8 makes a skirt's waist follow its cloth near exactly, at about the same fit time; the baked mesh's reduced levels keep 4 | 4 |

Cloth on a limb the garment wears, such as a sleeve or a trouser leg (one of its openings goes round that limb alone), keeps the body's
weights and never rides the chains, even when it hangs below `from=`; the build's note names the limbs.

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

On a garment built `[as=cloth]`, `bones()` says only the chains its `[bake]` fits the cloth to: `chains=`, `joints=`, `every=` and
`influences=`. The `[bake]` reads the words the cloth was built with, so build it again after changing them; its note says when the
file on disk has changed since.

Refused by name: `bones()` on a garment built `[as=outfit]` or static; any other word of `bones()` on `[as=cloth]`; `influences=` on
`[as=skeletal]`; no `from=` and no `hang()`; any value out of its range;
`every=` with `chains=` or `joints=`; `bones()` written twice in one garment; `except=` and `linked` (not words of `bones()`); a garment already built at that name on another skeleton (give it another name, or move the old one away).

## Check simulated cloth in the fastest motion it will wear

Live or baked is decided per clip on the `.gcmove` build line (`[bake]`); a baked clip is played as
[ANIMATION-HAIR-AND-CLOTH.md "Play a baked clip"](ANIMATION-HAIR-AND-CLOTH.md#play-a-baked-clip). A baked
garment attached directly under the body's mesh takes the body's bounds, so it is not culled while the body travels; attached under
anything else it keeps its own bounds and says so once in the log. Either way,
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
