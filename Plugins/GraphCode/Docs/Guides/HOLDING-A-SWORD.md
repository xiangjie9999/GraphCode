# Holding a sword (or any handle) firmly

*How to make a hand hold a sword, or any handle, firmly and fast: the three-pose grip written by values.
Everything below is grammar the published build accepted when the PresetSlash keys were built.
What is not shipped says "not available yet".
Route: [GCMOVE.md](GCMOVE.md) -> [HANDS.md](HANDS.md) "Holding on a MetaHuman body" -> this recipe.*

**A sword cut is always written on this route, never with generated motion.** A generated cut ([GENERATED-MOTION.md](GENERATED-MOTION.md)) does not read as a slash, and a generator has no sword in it, so author the grip, the poses and the timing by hand as below.

Measured on the BlueEdge MetaHuman sword body, right hand. Copy [Examples/SwordGrip/SwordGrip.gcmove](../Examples/SwordGrip/SwordGrip.gcmove) into your file; the
shipped working example is `Content/GraphCodeExamples/PresetSlash_20261118/PresetSlash_Keys.gcmove`.

## The recipe in one screen

Three poses, one by one: the hand open, then four fingers closed, then the thumb on top, each looked at before the next:

```gc
Grip = surface(part=Sword, solid=collision)        # the handle as a collision surface (the build's audit reads it)
# in EVERY key, in this order:
  $Hand(wrist=-30, wrist_side=2, left=false)   # the wrist gives the square look, off its stops
  $SwordSeat     # 1. the SEAT by geometry: turn 22 X, 4 Y, shift 2.124 cm: the open hand touches the handle, nothing inside
  $SwordFist     # 2. the four FINGERS by plain values, each segment touching the handle within the flesh's 3.5 mm
  $SwordThumb    # 3. the THUMB by plain values on top
```

No collision forms and no `collision(self, $Grip)` slide: the build's final audit reports any pass-through and refuses the key.
Keys are one frame (`clip(frames=1)`). The values are in [Examples/SwordGrip/SwordGrip.gcmove](../Examples/SwordGrip/SwordGrip.gcmove);
they are fitted for this handle on this body (section 2A says how to fit another).

## 2A. The three-pose method

**Measure the open hand against the handle FIRST.** A seat that turns the handle INSIDE the open hand (a +20 turn about X put it 12 mm through the thumb base) makes every collision stop fight: the thumb freezes at its base, the build refuses with start-overlap, and fingers stop on the thumb.

**1. Seat by geometry, not by builds.** Read the body's reference-pose skin (each vertex with its dominant bone) and the handle's
collision solid (for BlueEdge a 3.3 x 2.64 cm rounded box, its axis 1.075 cm out along the socket's +X), and place the handle so the
open hand touches it with nothing inside. Use the MESH's own reference pose, not the
skeleton's (they differ by ~12 cm at this hand). The shipped seat: 22 about palm_r X (the handle along the finger-root line), 4 about Y
(the pommel end into the heel), then `shift(palm_r, axis=(-0.0789,0.9193,0.3856), by=2.124)` (cm, exact; in the turned frame). Open
hand, mm of gap: heel 0.2, index root 0.0, pinky root 0.2, middle metacarpal 0.9, ring root 2.1, thenar 2.3, index metacarpal 2.4,
ring metacarpal 3.2, middle root 5.0. The shift plays because palm_r's retargeting is `Animation` on SK_BlueEdgeBody_Skeleton
.

**The square look comes from the wrist, not from turning the handle in the palm.** Handle to forearm at the cock key: 71.9 deg with
`$Hand(wrist=-30, wrist_side=2)` (the hand's side reads 29.8 against its 30 stop). `wrist_side` is toward the little finger and LOWERS
the angle on this body (5 / 15 / 25 gave 53 / 45 / 37 deg at seat 0).

**2. The four fingers by plain values.** Calibrate each joint's axis once (one clip with every finger joint folded 20 and each
knuckle turned 5 sideways; fold = the bone's -Z, side = +Y), pose the skin on those axes and fit each finger's knuckle, middle and
tip so each segment touches the handle 0.5-2.5 mm into the skin. The published 30 mm-handle angles
(Shimawaki 2019) put every finger 13 mm through a handle seated at the roots and the build refused them. Shipped, as written
(knuckle / middle / tip; side): index -2 / 54 / 13, side -6; middle 15 / 43 / 20.5; ring 15 / 33 / 33.8, side +4;
pinky 0 / 20 / 10, side +8 (+ = toward the thumb, closing the spread). The rig reads them higher (its rest curl): index
6.4 / 67.5 / 26.1, middle 23.8 / 53.1 / 33.2, ring 21.7 / 42.5 / 45.5, pinky 4.6 / 32.1 / 25.6. Contact, mm (- = into the skin):
index -2.3 / +2.9 / -2.4, middle -0.6 / -0.5 / -1.1, ring -0.9 / -2.2 / -0.7, pinky -2.4 / -1.2 / -2.0.

**3. The thumb by plain values**: thumb_01_r fold -30, twist 17 (clamped 1.9 at its 17 stop),
thumb_opp_r 47.5, thumb_roll_r twist 16, thumb_02_r fold -10, thumb_03_r fold 5. Its middle segment and tip rest on the handle
(-0.3 / -0.5 mm) and the tip on the middle fingertip; the build's own hull check passes it (opposition 45 put the tip 5.5 mm into
the middle fingertip and was refused). The capsule model reads about 4 mm shallower than the build's hull check: the build is the proof.

**Thumb ranges against anatomy** (Barakat, Field & Taylor 2013, Hand (N Y) 8(2):179-182, 100 adults, active): IP flexion 88 +- 2.3
= the rig's thumb_03 stop (88); MCP flexion 60 +- 5.5 = thumb_02's 60 (the build prints it as 40: its native frame is offset 20);
CMC palmar/radial abduction 61.2 / 62.9 against thumb_01's side +-20, tighter, but widening it changed nothing (the fit chose side 0
at +-20 and at +-62.9). thumb_opp_r WORKS -12.7 to 77 on this body ("asked -30.0, past its stop at -12.7 (range -13 to 77)"),
not the declared -30 to 60.

## 1. The rig lines a held prop needs (once per body)

Without these, either the cut is refused or the thumb cannot oppose, or a cut with the square seat takes three times too long.
In `MetaHumanSwordRig.gcrig`, `joints { }`:

```gc
thumb_opp_r  [range=(-30, 60), closes=in, velocity=1000, accel=26000, ramp=0.04]   # works -12.7 to 77 on this body (2A)
thumb_roll_r [twists=(-45, 45), velocity=1000, accel=26000, ramp=0.04]
palm_r       [velocity=2500, accel=150000, ramp=0.015]
upperarm_r   [... velocity=1100, accel=25000, ramp=0.025, twist_velocity=7000, twist_accel=500000 ...]
lowerarm_r   [twist_velocity=2000, twist_accel=150000]
```

- `palm_r` is the skinless carrier the sword rides (a socket with `bone=palm_r` on hand_r, HANDS.md "Holding on a MetaHuman
  body"). Give it **the hand's own references** (hand_r: 2500 / 150000 / 0.015). With none, an effort-timed cut refuses with
  "accel=100% is a share of palm_r's reference acceleration, and the rig declares none for it". No range: it is not a joint a pose bends.
- `thumb_opp_r` and `thumb_roll_r` stand at thumb_01_r's place (`points { }` plus `chains { thumb_r = thumb_01_r -> thumb_opp_r ->
  thumb_roll_r -> thumb_02_r -> thumb_03_r }`). They take **thumb_01_r's references** (1000 / 26000 / 0.04); with none the cut
  was refused the same way (thumb_opp_r's reference acceleration). The ranges are the VR hand's sourced ones.
- Any other carrier or hinge you add that a clip turns needs the same three references copied from the nearest real joint.
- `twist_velocity=` / `twist_accel=` give the arm's turn about its own length a speed and acceleration of its own (sourced; the citation sits on the rig's lines). A square handle makes a
  cut turn the forearm and upper arm about their length fast; timed against the swing figures the same cut took 2.79 s, with
  them 1.14 s. A line that states only these two keys keeps every other key the parent gave the joint.

## 6. What NOT to do

- **No per-key seat, no collision-seated carrier.** It breaks the cut ("not a held leaf"). Same `$SwordSeat` in every key.
- **No staged / multi-frame fist.** A staged closing makes `collision()` slide for minutes, and the thumb ends different in every key. Keep keys to one frame.
- **No reach to the thumb target** (`reach(thumb_r, contact=ThumbPad_R, to=index/middle joint)`): the thumb chain is 9.2 cm and the
  targets were 9.5 to 10.9 cm away, so it ends 2.6 to 3.6 cm short with the thumb lying in the palm. Values, not a reach.
- **No closure solver.** A grasp closure solver is not available. Keep the accepted grip and change the finger **values** only.

## 8. Open gaps (not shipped)

- **The thumb pad on the index middle segment (measured):** with the handle at the finger roots the index's first segment lies
  over the handle top, so the thumb tip stops on it, 2.7 cm short of the index middle segment where the iaido photo has it. Not the
  thumb's stops (fitted with the sourced ranges, a free opposition and thumb_02 to its real stop: 2.70-2.73 cm) and not this seat
  (moved 0.5 / 1.0 cm toward the palm centre: 2.71 / 2.58 cm, and at 1.0 cm the handle no longer touches the index side). Open.
- **Left hand**, and props other than the BlueEdge sword: not measured. A different prop on its own socket needs its own seat fit.

## 9. Checklist for the next prop

1. Rig as section 1; palm_r's translation must play (retargeting `Animation`).
2. Pose 1: measure the open hand against the handle's collision solid; place the handle touching (0-2 mm), nothing inside (2A.1).
   The square look from the wrist.
3. Pose 2: calibrate the finger axes, fit the four fingers by values (2A.2); build; the audit must accept it.
4. Pose 3: the thumb by values (2A.3); the build's hull check is the proof of no pass-through.
5. One pose at a time, each judged (render palm side, thumb side, heel) before the next. Then plan the cut.
