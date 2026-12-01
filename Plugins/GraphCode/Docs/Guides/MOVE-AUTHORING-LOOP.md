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

## The loop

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
   matters: where it is, relative to something real, and *why* (what it follows from). For each stretch: what moves first,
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
5. **Write the poses as formulas** ([a pose with values](POSES.md#a-pose-with-values)). Every line traces to a sentence.
   Put `note(...)` lines in the pose that read the facts back: an elbow's angle, the knuckles' height, a foot's heading.
6. **Build cheaply and read the notes.** Every fact you asked for must hold in the built pose before you open a picture.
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
