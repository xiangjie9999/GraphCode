# The authoring loop: reason the motion out, say it in sentences, plan, then write the `.gcmove`

Read this before the first line of a motion that has more than one pose (a strike, a cut, a throw, a kick, a dance step).
The poses and the timing are the last things you write. What comes first is being able to say, in plain sentences, what
the motion does and what each pose is. [GCMOVE.md](GCMOVE.md) says which words exist; this page says in what order to
work, so the person who asked gets a motion they can steer in words.

## Quick start

**What it makes:** a motion you can explain and steer in words. Use it for any `.gcmove` with more than one pose.

Write the sentences first, as comments above the poses. A complete small file (the stage character turns its head while the
left foot stays planted):

```gcmove
gcmove 1 character:/Game/GraphCodeExamples/MetaHumanStrike_20261025/BP_StrikeStage part:Body worn:SkeletalMesh
         ik_rig:/Game/GraphCodeExamples/ParamPoses_20261116/IKR_PoseBody
         controls:/Game/GraphCodeExamples/ParamPoses_20261116/PoseBody
         presets:/GraphCodeMove/Presets/Human/HumanBody
         into:/Game/Animations/Examples fps:30
build {
  A_LookLeft = $LookLeft
}
Floor = ground(z=0.85)
# 1. AHEAD: he faces forward.
Ahead = pose(from=reference) {
  aim($Look, from=$Face, toward=forward, up=up)
}
# 2. LEFT: the head has turned 20 degrees to his left; the body does not follow.
Left = pose(from=reference) {
  aim($Look, from=$Face, toward=(forward, left=20), up=up)
}
Keys = pose(steps) { $Ahead, $Left }
LookLeft = clip(frames=18) {
  $Keys
  plant(leg_l, on=$Floor)
}
```

1. **Write** the sentences, then the file. **Build:** `gc_apply create:true` (`dry_run:true` first; read every note).
2. **See it:** `gc_render` the path and the frames ([VALIDATION.md](VALIDATION.md#judge-a-clip-on-its-trails-and-its-graph)).
3. **Change one thing** by editing the sentence first, then the declaration it names, and rebuild.

| It looks wrong | Change this |
|---|---|
| A pose reads right in a note and wrong in the picture | Look from above and the side; fix the sentence, then the pose |
| The limb snaps or wraps the face | Give the hand and the elbow their own poses and times |
| A foot slides or snaps | Keep it planted for the whole clip; turn it on its ball (see Pitfalls) |
| The strike brakes at the mark | Put `reach(...) [key]` in the contact pose, not in the clip |
| A path bends | Declare it on the timed list (`path=`, `point=`) instead of adding poses |

## How big? Dramatic unless told otherwise

If the person does not say how big the motion is, author the dramatic version: a real wind-up opposite to the action,
the strike fast, a follow-through that carries past the target and settles, the hips leading and the free hand
countering, the key poses drawn large, and a slow load, fast strike, slow recovery. Write the wind-up and the
follow-through as sentences like any other pose in step 3. When they ask for "simple", "subtle" or "small" (or for
"heavier", "bigger", "anime"), change only the knobs in
[GCMOVE.md](GCMOVE.md#when-the-person-asks-for-simple-or-for-more) and rebuild; do not rewrite the poses.

**A wind-up has the elbow bent, and the body bends with it.** In a wind-up the working arm is gathered: the hand close
to the body, the elbow bent (a kick: the knee), so the limb has length left to open through the strike. An arm already
long at the wind-up has nothing to release, and the strike reads stiff. The trunk usually bends with the wind-up too:
it turns away from the strike, tips and rounds toward the gathered limb (`$Back(lean=, side=, twist=)`), and unbends
through the strike. How much the legs and hips join depends on the motion: a heavy cut or a throw sinks the knees and
turns the hips far; a jab hardly moves them. Say which in the wind-up's sentence, and read the hips' height back
(`note('pelvis above the floor, cm', dist(point(at=(up=0)), point(bone=pelvis), up))`) so the sink and the rise are
numbers you can see. Say it in the wind-up's sentence ("the grip gathered in by the left
hip, the elbow bent"), put the hand's place well inside the arm's reach (three quarters of its length from the
shoulder, or less), and read the elbow back on that pose:
`note('elbow inside angle, degrees', angle(point(bone=upperarm_r) - point(bone=lowerarm_r), point(bone=hand_r) - point(bone=lowerarm_r)))`
(180 is straight). The arm is long only at the contact and after it.

## Four rules for every motion

These apply to every motion, not only simple ones. This page is their one home; the other Move guides link here.

1. **Work from the guides and your own sentences. Do not browse earlier takes of the same motion** (old test folders,
   earlier `.gcmove` files of the same cut). They carry the old approach. Ask the help for the words you need.
2. **Declare the exact intent first, in every single detail, before any file or tool call.** Write out the whole motion:
   every pose and every stretch, with the hips, the chest, the weight, both hands and, for a weapon, where the blade is
   and where it points (step 3 below).
3. **Layer everything, with formulas.** The body, the working arm, the free arm and the wrist or grip are each a layer
   whose values are calculated. One action pose is built on those layers, with one value that says where in the action it
   is; each key pose is a call of it. A key pose of preset numbers typed per key is not a layered pose.
4. **A pose is declared, not tuned.** If the hand belongs beside the shoulder, write a place there and reach to it. A held
   blade is four declarations per pose, and the build holds each: one grip for every pose (`$SwordArm(let_go=25)`, only
   `let_go` changes), where the upper arm points, which is where the ELBOW is (`aim(upperarm_r, toward=...,
   relative=...)`), where the BLADE points and where its EDGE faces (`aim($ArmF, from=$Blade, toward=..., up=...,
   relative=...)`, `ArmF` being the two arm bones without the hand), and
   at a contact the cutting part onto the mark (`shift(pelvis, from=$Cutting, to=$Mark, frame=character)`).
   Always write `relative=` on an aim. Never pick a preset parameter, type a joint number or a forearm twist, and imagine
   where the hand or blade ends up. Do not guess numbers: if a hand belongs at a position, put it there. A held sword has
   the same grip throughout. Control every part of the pose in the file, rather than only measuring afterwards. The full
   form and its worked example (a two-cut combination's keys file): [A held blade in a key pose](HUMAN-THROW-AND-STRIKE.md#a-held-blade-in-a-key-pose-declare-the-grip-the-blade-and-its-edge).
   The notes then read each declaration back as met, or as a joint named that could not hold it; a miss is fixed by
   changing the declaration, not by nudging numbers.

What goes wrong without rule 4: a sword arm computed from `ArmReach` angles and a cut-plane formula needs a reckoned
shoulder, a "lead" angle and a palm length to make the cutting part land. After five rounds of tuning it still missed the
target by 10 to 13 cm and the blade lay about 10 degrees off the plane.

Small snippets of rules 3 and 4. They are assembled only from forms the help (`gc_describe kind:"move"`, blocks `places`,
`constraints`, `poses`) and [MOVE-PARAMETRIC-POSES.md](MOVE-PARAMETRIC-POSES.md) show; run a dry run before relying on one.
The bones (`sword3_r`, `blade_r`, `arm3_l`) are the BlueEdge sword rig's; use your character's own.

```gcmove
# Layers: each part is a pose with values. A place is handed in and written where it is used
# ("A word inside a place handed in a call", MOVE-PARAMETRIC-POSES.md).
WorkingArm = pose(to=none) { if ($to != none) { reach(sword3_r, to=$to) } }
FreeArm    = pose(to=none) { if ($to != none) { reach(arm3_l, to=$to) } }
# The action pose: `stage` (0 wound up, 1 through) says where in the action it is; the rest is calculated from it.
# `from` and `at` are reserved pose words (see below): do not name a value either.
Cut = pose(stage=0, stage_min=0, stage_max=1, back_up=25 - 20 * $stage, back_back=5 - 25 * $stage) {
  $WorkingArm(to=point(bone=upperarm_r, at=(up=$back_up, back=$back_back), relative=spine_05))
  $FreeArm(to=point(bone=upperarm_l, at=(back=10, down=10), relative=spine_05))
}
WindUp = pose(from=reference) { $Cut(stage=0) }
```

```gcmove
# Declared, not tuned. Places in the body's own words (block:"places"):
BesideShoulder = point(bone=upperarm_r, at=(up=25, back=5), relative=spine_05)   # above and behind the shoulder, rides the chest
Cutting = point(bone=blade_r, at=(60, 0, 0))                                      # the cutting part, declared on the blade
Neck    = point(at=(forward=124, up=145))                                         # the mark
Blade   = frame(bone=blade_r, toward=+X, up=+Z)                                   # +Z is the edge
ArmF    = bones(upperarm_r, lowerarm_r)                                           # no hand_r: the grip's wrist stays
Wound = clip(frames=1) {
  $SwordArm(let_go=25)                                                            # the one grip, the same in every key
  aim(upperarm_r, toward=(forward, right=45, down=10), relative=level(spine_05))   # the elbow: forward and out to the right, a little under the shoulder
  aim($ArmF, from=$Blade, toward=(back, up=20), up=(up, right=25), relative=level(spine_05))  # blade points back, edge faces up and right
}
# At a contact, in a key: shift(pelvis, from=$Cutting, to=$Neck, frame=character)  (the body brings the cutting part to the mark)
```

Do not write these for a held blade: `reach` to a `frame(...)` (it makes up the facing with a wrist on its stops), `aim` on a
group that includes `hand_r` (it resets the grip's wrist), a typed forearm twist, `swing(hand_r, point=blade_r, ...)
[last]` as the way a key points the blade, and an `aim(upperarm_r, ...)` written
just to place the elbow: it switches the build's choice of the elbow off, the upper arm then stands where you wrote it
whether or not the forearm fits its range.

Measured findings:

- `from` and `at` are reserved pose words, refused as a pose's value names ("a pose is entered from=previous ... or
  from=reference"; "pose(at=) is a moment of a source clip"). Name the value `stage`, `share`, `wind`.
- A `brief:true` apply reply leaves out your own `note(...)` readings; read the full reply when a note is the proof.
- In a wide stance `knees=` alone left both legs at 100% of their straight length: the hips' `drop=` has to account for how
  far apart the feet stand.
- A clip-wide `collision(self, $Sword)` dry run of a 250-frame clip took 457 s, nearly all of it the per-frame collision fit
  (about 2 s a frame). While drafting, build without the clip-wide collision, judge the path, and add collision last.
- Send `gc_render` calls one at a time: the editor does not answer other calls while it draws, and parallel submissions come
  back "did not receive a reply".

What the build says back, in its own words (from the help): a joint "could not be turned ... N degrees short";
a reach "ends at least N cm short" or reports a miss when a point "cannot meet its mark within the limits".

## The steps, in order: how every joint lands where the sentences say

Say it, give the body its words, work every direction out in the file, declare what the limb carries, read every joint
back, and only then look. Steps 1 to 6:

1. **Say every pose and every stretch in sentences first** (the four rules above and steps 1 to 4 of the loop below).
2. **Give the body its own words** through the presets: the hips, the chest behind the hips, the knees, the weight, the
   lean (`$Stance`, `$Torso`, `$Back`; ask `gc_describe kind:"move" block:"poses"`). The limbs ride this body.
3. **Work each direction out IN THE FILE** with direction values and formulas. A name holds a direction, a formula turns
   or mixes it, and the aim takes it. Never do the arithmetic outside the file and type the result. A cut's plane or a
   palm's wipe is written ONCE as two directions, and every pose says only how far along it is. This builds (a left palm
   wiping through a plane; the file's header names your character, its `ik_rig:` and the `presets:` line; the bones are
   the MetaHuman rig's):

   ```gcmove
   Palm = frame(bone=hand_l, toward=+X, up=+Z)       # fingers along +X, the palm's face is +Z
   PalmAt = point(bone=hand_l)
   FingersAt = point(bone=hand_l, at=(10, 0, 0))
   ArmL = bones(upperarm_l, lowerarm_l)              # the two arm bones, not the hand
   Start = (forward, left=10, down=20)               # the fingers' direction at the start of the wipe
   Finish = (forward, left=55)                       # and at the end
   Plane = unit(cross($Start, $Finish))              # a positive turn about this carries Start toward Finish
   Wipe = pose(past=0.0) {
     aim($ArmL, from=$Palm, toward=turn($Start, around=$Plane, by=$past), up=turn($Start, around=$Plane, by=$past + 90), relative=character)
     note('fingers as built', $FingersAt - $PalmAt, as=direction)
   }
   Half = clip(frames=1) {
     $Hand(curl=0.2, right=false)
     $Wipe(past=0.5 * angle($Start, $Finish))        # halfway along the plane: 24.2 degrees
     note('half way as written', turn($Start, around=$Plane, by=0.5 * angle($Start, $Finish)), as=direction)
   }
   ```

   The two notes print the same direction: the fingers stand where the formula says. Functions: `unit`, `cross`, `dot`,
   `len`, `turn(v, around=, by=)`, `angle(a, b)` (degrees, a number), `heading`, `rise`, `sin`, `cos`, and `a * v`, `v + w`.
   Three traps. A positive turn about `unit(cross(a, b))` carries a toward b. `cos(t) * a + sin(t) * b` is t degrees from
   a only when a and b are 90 degrees apart; part of the way from a to b is `turn($a, around=unit(cross($a, $b)), by=t *
   angle($a, $b))`. A direction value is read in the `relative=` of the verb that uses it, so write the same `relative=` on
   every verb using the same values.
4. **Declare what the limb carries WHOLE, and let the build choose the joint in between.** The hand's or tool's
   direction and facing is one aim of the limb's two bones: `aim($ArmL, from=$Palm, toward=..., up=..., relative=...)`.
   With nothing else aiming either bone, the build chooses where the upper arm (or the thigh) points so that the frame is
   held and every joint is inside its range, and says what it chose. That choice is for the joints' room: it does not look
   at the body or at how the limb should look. Where that matters, write the upper bone's aim yourself before the limb's
   aim; a held blade in a cut always does (`aim(upperarm_r, toward=..., relative=...)`, the elbow), because left to the
   build the forearm ended 3 to 5 cm inside the chest in five keys out of five. A hand's or
   tool's PLACE is a `reach(<limb>, from=<a point the limb carries>, to=<place>)` on the same limb, or, at a contact,
   `shift(pelvis, from=$PalmAt, to=$Mark, frame=character)` so the body brings it. This builds (the palm stands where a
   forward, left and slightly down direction with the palm facing left and up needs; `Mark` is near that place):

   ```gcmove
   Mark = point(at=(forward=26, left=45, up=116))
   Touch = clip(frames=1) {
     $Hand(curl=0.2, right=false)
     aim($ArmL, from=$Palm, toward=(forward, left=20, down=10), up=(left, up=30), relative=character)
     shift(pelvis, from=$PalmAt, to=$Mark, frame=character)
     note('palm to the mark, cm', dist($PalmAt, $Mark))
   }
   ```

   The build says back (line numbers are yours): "line N: '$ArmL' holds its frame whole (toward= and up=) and nothing
   else turns its bones, so the engine chose where 'upperarm_l' points (frame 0): (down, forward=3, left=39)
   relative=character; 'lowerarm_l' is twisted -84.9 degrees (range -90.6 to 90.6); the angle between 'upperarm_l' and
   'lowerarm_l' is 112.3 degrees (180 is straight); the closest each joint comes to a stop: 'upperarm_l' 50.6,
   'lowerarm_l' 5.7, 'hand_l' 16.8 degrees; of those in range, the one that leaves the shift on line N the least to
   bring: its point 3.0 cm from its mark.", the shift's "'pelvis' moved 2.98 cm ... of 2.98 asked", and the note reading
   0.00 cm. Order of choosing: every joint in range; then, with a `reach` or a `shift` written for the same limb, the
   direction that brings its point nearest the place; then the most room from the stops, nearest where the limb was. `toward=` alone never chooses. Your own `aim(upperarm_l, ...)` switches the choice off for that pose.
   The common refusal: a limb whose frame cannot be held in range says "WARNING line N: no direction of 'thigh_l' holds
   '$LegL''s frame (toward= and up=) with every joint inside its range ...: the nearest is 41.9 degrees past a stop
   ... Turning up= 47 degrees about the toward= direction (to (right, forward=31, up=36) relative=character) lets every
   joint stand in range; that is advisory, the file is built as written". Change the declaration it names (the `up=`,
   here); do not add a joint. A reach and an aim written on one limb that cannot be both solved says "could NOT be solved
   as one limb ... N cm off at the nearest: move the place, or let the body bring it (shift)": move the place or use the
   shift. For a held blade, see [A held blade in a key pose](HUMAN-THROW-AND-STRIKE.md#a-held-blade-in-a-key-pose-declare-the-grip-the-blade-and-its-edge).
5. **Read back EVERY joint before you look.** `gc_apply` with `dry_run:true` (a file of four one-frame keys answers in
   about 10 to 15 seconds), then read: the chosen-direction note and "the closest each joint comes to a stop", any
   WARNING, "NOT CLEAR OF THE BODY", the shift's "moved N cm", and your own `note(...)` lines: `note('blade as built',
   $BladeAlong - $BladeAt, as=direction)`, `dist(a, b, up)`, `angle(...)`, a leg's percent of its straight length (99
   to 100 is a locked knee). A miss is fixed by changing the DECLARATION the note names, never by trying numbers.
6. **Then look.** `gc_render` the built key from the front and the side (camera azimuth 0 is the front, 90 the side,
   180 is behind), then time the motion file and look again.

## The loop

0. **Start from rules 1 and 2:** no earlier takes, the whole motion in sentences, before any tool call.
1. **Name the motion, its moments and the stretches between them.** For example: guard, coil, wind-up, drive, contact,
   follow-through, pull-back, home; and the seven stretches that join them. Write the list before anything else.
2. **Reason the motion out before making it.** Start from what the motion is FOR and work out what must follow: where
   the force goes, so which way the end must be travelling when it arrives; where it has to start to get there; what
   drives it (legs, hips, trunk) and what is only carried; what must stay covered or balanced meanwhile; how it comes
   to rest. Write that down as a few numbered sentences before any pose. If you have a reference (a video the person
   gave you, a recording, a measured description in [HUMAN-THROW-AND-STRIKE.md](HUMAN-THROW-AND-STRIKE.md)), check your
   reasoning against it and correct the sentences; if you have none, list the points you are least sure of so they can
   be checked on the first film. Type no value until the reasoning is written.
3. **Write intent sentences, one numbered block per pose and per stretch.** For each pose, one sentence per body part that
   matters (the hips, the chest, the weight, both hands, and for a weapon where the blade is and where it points): where it is, relative to something real, and *why* (what it follows from). For each stretch: what moves first,
   what path the end takes, where it is fast. A word like "wind-up", "follow-through" or "recovery" is not a sentence;
   reason it out until it says where the fist, elbow, hips and weight are and in what order they arrive.
   **Three sentences are in every pose, whatever the motion, because they are what makes it believable:**
   - *the hips' twist*: where the hips face and how far ahead of the shoulders they are. The hips go first; the twist
     must be large enough to see;
   - *the free hand*: what the limb that is not doing the work does. It covers, counters or pulls back; it is never
     left where the last pose put it;
   - *the body brings it*: which of the legs, hips and trunk is carrying the working limb at this moment. The limb keeps
     its shape and rides them. If the limb's own joint does most of the travel, the pose is wrong.
4. **Decide the arguments, and what follows from them.** The author says: a hook's range, where the hips and shoulders
   face, how far he sinks, where the weight is, the lean, the elbow's swing. The rest is *calculated* from those (the
   elbow's angle from the range, the arm's directions from the triangle it makes, the lean shared out by the hips' turn).
   Body measures are read from the character with a `dist(...)` default, never typed. A number is allowed only with its
   meaning written beside it.
5. **Write the poses as layers of formulas** (rules 3 and 4 above; [a pose with values](POSES.md#a-pose-with-values)). A hand or
   blade that has a place is declared as a place, not reached by a chosen parameter. Every line traces to a sentence.
   Put `note(...)` lines in the pose that read the facts back: an elbow's angle, the knuckles' height, a foot's heading.
6. **Build cheaply and read the notes.** Every fact you asked for must hold in the built pose before you open a picture;
   each declared place and direction comes back as met or as a miss, and a miss is fixed in the declaration.
   A note that disagrees with the sentence is the next thing to fix.
7. **Time it from the reasoning.** Give each stretch the time its sentence implies (a load slower than the strike, a
   return longer than the strike), not even spacing; use a reference's ratios where you have one. Declare the end's path on the
   timed list (`path=`, `point=`; ask `gc_describe kind:"move" block:"poses"`) instead of adding poses to bend it. Name the
   pose the end lands on (`strike=`) so you know where it is fastest. Give a stretch its own length with `seconds=(...)`.
   Put no rest where none is meant.
8. **Look, in this order.** First the path pictures: the end's trail from above, from the side and from the front, with
   its speed graph ([VALIDATION.md](VALIDATION.md#judge-a-clip-on-its-trails-and-its-graph)). Then each stretch frame by
   frame at full size from at least two sides. Say the worst thing you see first. A side view hides a forearm that points
   across the body: look from above before you call an arm long or short. On every film check the three sentences of
   step 3: the hips' turn against the shoulders' (from above), the free hand's own trail (it must move), and the trails
   of the hips, chest and head (they must show the drive, not sit still under a moving arm). Then the feet: plot how far
   the ball of each foot travels across the floor, frame by frame. A foot that bears weight stays on its spot; a line
   that wanders is a slide and a one-frame step is a snap, and the eye catches both when the motion stops.
9. **Show it and take direction in words.** Give the person the film and the path picture, and say what you see is
   still wrong, worst first. Their direction will be about what the *body* does ("the elbow stays up while the hand
   comes home"), not about values: turn each sentence into a change of the declaration, rebuild, show again. Where you
   can, have a fresh reviewer who has not seen your sentences watch the film first and give at most three such
   instructions. Check an eyeballed claim against a measured note before acting on it, and do not change one value
   back and forth.
10. **When something reads wrong, find the cause before changing anything.** Go through the frames, name what is wrong
    ("two motions of one limb blended into one", "the elbow arrives before the hand"), then fix the *declaration* that
    caused it. Adding a pose to patch a path usually adds a corner.
11. **When the words cannot say what the sentences say, say so.** Tell the person which sentence the file cannot state
    yet and what you did instead. Do not hide it behind a workaround of typed numbers.

## What it looks like in a file

One pose of a heavy lead hook. The sentences come first and the lines below answer them one by one. `$Body` and
`$HookAt` are formulas defined earlier in the same file, built on the human body preset's own words.

```gcmove
# 5. CONTACT: turned through (hips 58, shoulders 55), the legs pushing him up out of the sink (13 to 10, the rear knee
#    still soft) and round, three quarters of the weight's way onto the lead foot, leaning forward; the lead foot has
#    pivoted on its ball with its heel up; the arm as calculated for a hit two thirds of the arm's length in front of
#    the chest, at chin height.
ContactPose = pose(from=reference) {
  $Body(hips=58, shoulders=55, sink=10, onto_lead=0.75, lean=15, lead_toes_in=35, lead_heel=18, rear_heel=8)
  $HookAt(through=55, range=0.68)
  note('lead elbow inside angle, degrees', angle(point(bone=upperarm_l) - point(bone=lowerarm_l), point(bone=hand_l) - point(bone=lowerarm_l)))
  note('knuckles above the lead shoulder joint, cm', dist(point(bone=upperarm_l), point(bone=middle_01_l), up))
}
```

The author's argument is `range` (how far in front of his chest the fist lands, as a share of the arm laid straight).
The elbow's angle is not typed; it follows from the range. The comment above the formula says what each part of it is:

```gcmove
# range   how far in front of his own chest centre the knuckles land, as a share of the arm laid straight
# The elbow's angle FOLLOWS from the range: the shoulder joint's place once the chest has turned `through`, the line from it
# to the place of the hit, and the triangle upper arm / forearm-and-fist / line give the angle seen from above.
HookAt = pose(through=55, range=0.68,
              upper_arm=dist(point(bone=upperarm_l), point(bone=lowerarm_l)),
              fore=dist(point(bone=lowerarm_l), point(bone=hand_l)),
              fist=dist(point(bone=hand_l), point(bone=middle_01_l)),
              fore_fist=$fore + $fist,
              arm=$upper_arm + $fore_fist,
              line=sqrt($side * $side + ($range * $arm - $ahead) * ($range * $arm - $ahead)),
              elbow_flat=acos(($upper_flat * $upper_flat + $fore_fist * $fore_fist - $line * $line) / (2 * $upper_flat * $fore_fist)),
              elbow=acos(cos($elbow_flat) * cos($rise))) {
  $HookArm(through=$through, elbow=$elbow)
}
```

(`side`, `ahead`, `upper_flat` and `rise` are derived the same way in the full file; trimmed here.) Lengths of the arm come
from `dist(...)` on the character's own bones, so the same file fits another body. The `note(...)` lines are how step 6
works: the build prints the elbow's angle and the knuckles' height, and they must match the sentence.

A stretch has its own sentences too, because its order is what a viewer notices. The return of the hook is two things,
one after the other, and the sentences say so:

```gcmove
# first the KNUCKLES come back to their guard place by the shortest path, the elbow staying where the hook left it (up, out);
# then the ELBOW rotates back down, slowly, the knuckles staying in their place, while he comes up straight.
```

Each of those becomes its own pose (`PullBackPose`, then the guard) with its own time on the list, `0.18` and `0.40`
seconds: the second is more than twice the first because the sentences say "slowly".

## Pitfalls an author is tempted into

- **Typing joint angles or centimetres by feel.** If you cannot say what a number means or what it follows from, it is not
  ready. Say it in a sentence, then make it an argument or a calculation.
- **Choosing a preset parameter and imagining where the hand or blade lands** (rule 4), or tuning `ArmReach` raise, azimuth
  and reach until the hand looks right: declare the place and reach to it.
- **Judging from one view, or from numbers alone.** A pose passes its notes and can still look wrong from above. A pose
  that looks right in a still can still travel wrongly. Use the path pictures and several sides.
- **Calling a pose done from the build's facts without opening the render.** The notes prove the sentence was written; the
  picture proves it was right.
- **A recovery written as "the last pose turned a bit more".** A recovery has its own order: reason it out (step 2) and
  write the poses it passes through.
- **Letting the hand and the elbow travel together when the motion has an order.** Two motions of one limb blended into
  one wrap the forearm across the face and snap the elbow down. Give each its own pose and its own time.
- **Matching every measured amount and losing the motion.** A clip can agree with a study's figures and still look
  dead: a still trunk, a parked free hand, an arm doing all the travelling. The three sentences of step 3 come first; a
  measured amount adjusts them, it does not replace them.
- **Letting go of a foot so that it can turn.** A foot whose hold is released slides wherever the poses carry it, and
  taking hold of it again snaps it. Keep a standing foot held for the whole clip and let it turn on its ball. The roll
  holds the LOWEST of its listed points; `pivot=(on=Ball_L)` lets the heading turn while the ball is that point, it does
  not choose the ball. So list only the heel and the ball in `roll=`, draw the heel high enough for the ball to become the
  held point, keep that knee soft, and check the held point and the heading in the build. While the foot stays on its
  mark, keep its `forward_l=`, `out_l=` and `stance_turnout_l=` the same in every pose (`stance_turnout_l=` is the turnout
  the foot first stood at) and draw the turn with `turnout_l=`; the knees, hips and weight change as the move needs. For
  the rear foot use `stance_turnout_r=`, `turnout_r=`, `heel_r=` and `pivot=(on=Ball_R)`. A turn drawn without `stance_turnout_l=`, or left to the plant (`follow=`),
  swings the ball in the drawing or the ankle in the clip, and the solved foot tilts to make up the difference.
- **Standing a leg locked straight.** A standing leg laid dead straight has no length left: its foot can no longer stand
  where the stance puts it, so the heel lifts or swings round by itself and the clip shows a foot that twists through
  the move. Keep every standing knee soft, in the guard too. For a plant without `drive=`, read the build's note on
  any weighted key drawn at 99.9% or more of the leg's length. A rolling foot without a pivot also warns if its drawn
  heading is at least 5 degrees from the first heading of that stance. Use notes for finer readings, such as
  `note('rear leg, percent of its straight length', 100 * dist(point(bone=thigh_r), point(bone=foot_r)) /
  (dist(point(bone=thigh_r), point(bone=calf_r)) + dist(point(bone=calf_r), point(bone=foot_r))))` and
  `note('rear foot heading', heading(point(bone=ball_r) - point(bone=foot_r)))`. If a stance needs more bend, sit
  the body lower or bring the weight back in that pose.
- **Pinning a strike to its mark with a reach in the clip.** A reach whose weight rises around contact can pull the fist
  onto the mark after timing and brake it there. A saved build notes the reach if its effective weight changes by at least
  0.05 on the 0–1 weight scale over the five samples around contact on the struck chain. Read the as-played speed.
  To place a fixed mark, write `reach(arm_r_limb, from=$Knuckles, to=$Mark) [key]` in the Contact pose. For a strike
  that continues through the mark, draw a Carry pose beyond it and play both on the timed list.
- **Fixing a path by adding poses.** An added pose can introduce a sharp change in direction. Declare the path on the
  timed list and inspect where it bends.
- **Hiding a gap.** If the grammar cannot say it, report it (step 11); a typed workaround is a hidden defect.

## What to hand back

1. The film, and the path picture of the end (from above, the side and the front) with its speed graph.
2. What is still wrong, worst first, and anything the file could not state.
3. The reasoning and the intent sentences, numbered, per pose and per stretch.
4. The `.gcmove` file, with each pose's sentences above it and its facts read back by `note(...)`.
