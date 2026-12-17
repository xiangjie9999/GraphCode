# The animation index: before you write a `.gcmove`

**A human action starts with generated motion, when a generator is set up on your machine.** Write a prompt clip, `clip(prompt='A person walks forward.', frames=72, seed=7)`, pin the moments that matter with `keys=`, and put Move's words on top: feet planted from the generator's contact curves, reaches, collision, a held rifle. Words choose the action. They do not reliably choose left or right or a direction, so try other seeds and use keys. Read [GENERATED-MOTION.md](GENERATED-MOTION.md); set a generator up with [GENERATED-MOTION-SETUP.md](GENERATED-MOTION-SETUP.md). The hand-posed route below is the second route: use it when no generator is set up and for exact stylised poses. **A sword slash, or anything else a held blade does, is always written on the hand-posed route** ([HOLDING-A-SWORD.md](HOLDING-A-SWORD.md)): a generated cut does not read as a slash.

**On the hand-posed route, a motion with more than one pose starts with [MOVE-AUTHORING-LOOP.md](MOVE-AUTHORING-LOOP.md):** reason the motion
out, write each pose and stretch as plain sentences, plan, and only then write the file. Read it before the first pose.
Its four rules: no browsing earlier takes, the whole motion declared in sentences first, every part a layer
of formulas, and a pose declared (a place, a blade direction), never tuned by guessed parameters.

**What it makes:** a `.gcmove` is a text source that builds a native animation sequence for a rigged character from named poses, timing and contacts (plants, reaches, aims). Use it for any body motion you can describe in poses: a head turn, a punch, a step, a reach.

**Steps:** (1) write the file under `Content/`; (2) build it with `unreal_gc_apply` at the source's package path: `dry_run:true` to read the notes, then `dry_run:false` (pass `create:true` when the animation asset is new); (3) see it with `unreal_gc_render` on the built clip, or open it with `unreal_gc_open`; (4) change one thing and build again. Read every `WARNING` in the notes first.

**It looks wrong, change this:**

| You see | Change |
| --- | --- |
| A foot slides or lifts | the `plant(...)` line: add `roll=(Heel, Ball, Toe)` or check its `on=` floor height |
| A hand misses its mark | the place (`point(at=...)`, measured in character directions) or add `support=` and `[share=]` to the `reach` |
| The motion is evenly interpolated | time it by effort, `[accel=...]` on the pose list ([NATURAL-MOVEMENT.md](NATURAL-MOVEMENT.md)) |
| An arm passes through the body | write `collision(self)` in the clip |
| A joint clamps (`WARNING joint limit`) | change the asked pose or the rig range, not the timing |
| The build refuses a name | check spelling against the preset lists below or `gc_describe kind:"move" block:"<block>"` |

## Make it read: dramatic by default

When the person does not say how big, write the big version. A minimal motion reads as one pose changing into another;
a big one reads as an action, and "make it simpler" is then a one-line request
([the table below](#when-the-person-asks-for-simple-or-for-more)). Write all seven:

| Principle | In plain words | How to write it |
| --- | --- | --- |
| Anticipation | a real wind-up, opposite to the action: hips and chest turned away, weight loaded on the back foot, the limb drawn back | a pose of its own before the strike in the `pose(steps)` list (`Windup`); on the library cross `wind=`, on other strikes `load=` |
| The action, fast | the strike stretches take the most effort and arrive at the contact | one effort per stretch, `accel=(...)`; `point=$Fist, strike=$Hit`; `seconds=0.3, to=$Hit` for the time to contact |
| Follow-through | the limb and body carry on past the target, then settle | a pose after the contact drawn along the struck point's incoming direction ([POSES.md](POSES.md#a-strike-name-the-point-and-the-pose-it-lands-on)); on the cross `through=`; `stops=($Through=0.15)` rests the body at the end of the momentum; then a slow stretch home |
| Overlap | hips lead, then chest, then arm, then hand or weapon | `stagger=($Pelvis=0.2, $Spine=0.1)` beside `strike=`; on a swing `follow=proximal` |
| The whole body joins | weight shifts, the hips turn ahead of the shoulders, the free hand counters | hip turn and weight in every pose's `$Stance`/`$Torso` line; the free hand's own `reach(...) [key]` in each pose, so it moves ([MOVE-AUTHORING-LOOP.md](MOVE-AUTHORING-LOOP.md#the-loop) step 3) |
| Big key poses | the wind-up and the follow-through are drawn large; the contact stays exactly at its mark | the numbers in those two poses; the contact keeps its `reach(...) [key]` |
| Timing contrast | slow load, fast strike, slow recovery | the `accel=` list: a low first value, the highest at the strike, a low last value |

Big means big at the ends, not new bumps in the middle. A pose that is only passed must not show as a dip in the speed
graph, and a change of effort between stretches is a smooth one ([MOVE-PARAMETRIC-POSES.md](MOVE-PARAMETRIC-POSES.md)).
The rest of this page still holds: the back stays long (lean from the hips), the figure stays upright, and a
`WARNING joint limit` means a smaller pose, never different timing. The poses and timing are written as in the sections below.

### When the person asks for simple, or for more

| The person says | Keyed file | `$Strike(of=$Cross, ...)` line |
| --- | --- | --- |
| "simple", "subtle", "minimal", "small" | a small wind-up pose (or none), a small follow pose, no `stagger=`, one lower effort, `seconds=` about 0.2 | `drive=0.5, through=0.3, snap=0.2, all.Cross.wind=0.15` |
| "quicker", "snappier" | shorten `seconds=` (0.2); keep the wind-up's size | `snap=0.18` |
| "slower", "slow motion" | lengthen `seconds=` (0.6); keep every effort's proportion | `snap=0.4` |
| "heavier", "more power" | a larger wind-up pose, longer `seconds=` (about 0.4), a larger follow pose | `drive=0.85, snap=0.3, all.Cross.wind=0.9` |
| "bigger", "more", "huge", "anime" | the largest wind-up and follow poses the body allows, `stops=` at both, the strike effort 400%+ | `drive=0.85, all.Cross.wind=0.9, snap=0.4, speed=600, home=30` |
| "no follow-through", "stop on the hit" | drop the follow pose, `stops=` at the contact pose | `through=0` |
| "more body", "from the hips" | larger `stagger=` shares, more hip turn in the wind-up and follow poses | `drive=0.85` |

"Bigger" stops at the body's own joint range: at the top of a dial the build can refuse with the range it hit (for
example a back twist past 34 degrees on the shipped fighter, `twist_min=-34 to twist_max=34`); step that dial back
until it builds, or widen the range in the call only if this body really turns further. Change one row's knobs at a time and read the build's notes; the ranges are the preset's own (`drive`, `through`,
`all.Cross.wind` 0 to 1; `snap` 0.15 to 0.4; `speed` 20 to 600; `home` 10 to 300). A bare `wind=` on `$Strike` also sets the strike's own load effort (300 by default), so write
the cross's wind-up as `all.Cross.wind=`.

## Start with a complete file

Save this file as `Content/Animations/Examples/LookLeft.gcmove`. It turns the stage character's head while keeping the left foot planted. Use your character and rig paths if your project uses a different stage.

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
Ahead = pose(from=reference) {
  aim($Look, from=$Face, toward=forward, up=up)
}
Left = pose(from=reference) {
  aim($Look, from=$Face, toward=(forward, left=20), up=up)
}
Keys = pose(steps) { $Ahead, $Left }
LookLeft = clip(frames=18) {
  $Keys
  plant(leg_l, on=$Floor)
}
```

The first five lines are one header: `gcmove 1` declares the format and body, `ik_rig:` the IK chains, `controls:` the rig controls and contacts, `presets:` the names `$Look` and `$Face` come from, `into:` and `fps:` the output folder and authoring rate. Keep these bindings when trying the file. `build { }` lists each saved asset as `AssetName = $ClipName`, and a clip is saved only if `build { }` names it. A plant that holds the whole clip is written once in the clip body. A longer clip or higher frame rate asks the builder to solve more samples, so start with a short clip.

The first build of this file is verified: it produces `A_LookLeft` on the stage character.

## Stand first

Set the feet before shaping the arms. For a staggered orthodox stance, put the left sole ahead, the right sole
behind and out, and turn the rear toes out. Soften the knees to lower the pelvis. Turn the hips and chest about
a third of a right angle toward the rear side. The worked stance draws these placements with `$Stance` and
holds the feet through the two sole rolls.

Give the foot the rig contacts it rolls on. The pose controls the heel lift and turnout. The clip's plant holds the current
contact and checks the listed points against the floor.

At a weighted key of a plant that drives no root, the build notes a drawn leg at 99.9% or more of its two-segment
length. A non-pivoting rolling foot also gets a heading warning if its drawing is at least 5 degrees off the first
heading of that stance. Releasing the plant starts a fresh stance. The checks read the key drawing before the plant,
including an unpaced list written plainly (no timing words on it) within a fixed-length clip. When a stationary plantigrade leg without `drive=` runs out of
reach, the solve uses its drawn turn in character space to seek the held point under the turning hips.

```gcmove
plant(leg_l, on=$PracticeFloor, roll=(Heel_L, Ball_L, Toe_L))
plant(leg_r, on=$PracticeFloor, roll=(Heel_R, Ball_R, Toe_R))
```

These body words are available before you choose a named motion.

| What you want to place | Word | Where it comes from |
| --- | --- | --- |
| Foot spacing, soft knees, hips and weight | `$Stance(forward_l=…, forward_r=…, knees=…, turn=…)` | HumanBody |
| Trunk lean or twist | `$Back(lean=…, twist=…)` | HumanBody |
| Head and gaze | `$Head(look_at=$Place)` | HumanBody |
| Finger curl and wrist shape | `$Hand(curl=…, wrist=…)` | HumanBody |
| Free leg's direction and extension | `$LegReach(raise=…, azimuth=…, reach=…)` | HumanBody |
| Ankle and toes | `$Foot(point=…, toes_up=…)` | HumanBody |
| A fighting stance with the trunk posed | `$Torso(knees=…, weight=…, lean=…, twist=…)` | HumanFight |
| Starting a fight in guard | `$Guard(crouch=…, blade=…, width=…)` | HumanFight |

For a one-legged pose, `$Torso(feet=left, …)` places the left foot and puts the weight over it. Place the free
right leg with its own line, such as `$LegReach(raise=80, reach=0.6, left=false)`. Use `feet=right` for the
other support side.

## Put each fact where it holds

A fact in a key pose holds at that key. A line on the clip holds for the whole clip, including between keys, unless its weight changes over time.

- Write the strike's contact reach inside the hit pose and give it `[key]`. The worked punch solves that pose on its own so the clip can travel to it and leave it. Check that the build receipt lists the hit pose as solved alone. A `point(at=(forward=…, up=…))` uses the character's own directions and stays fixed as its chest turns. Use `from=` to name the knuckles or ball of the foot that should meet the point.
- Put a glove guard that lasts through the motion on the clip. A `point(bone=head, at=(…))` carries its offset with the head. Put a support-foot plant on the clip for as long as that foot should stay down.
- Give each body part one placement owner at a time. For a kick, the chamber key can give the knee its direction and the hit key can place the ball of the foot. The chamber's thigh direction belongs to the chamber.
- For HumanFight's `$Kick` call, put four entries in `poses=` for ready, chamber, contact and return. Give `load=` and `hit=` the corresponding pose names. Give `point=` the named contact point on the kicking foot, such as `$RearBall`. Use `carry=$Rechamber` with a fifth entry between contact and return to draw the leg folding on its way home. See the [front-kick build line](HUMAN-THROW-AND-STRIKE.md#an-authored-front-kick).

Write numbered sentences describing each part before its pose, and number the intended changes between poses the same way. Mark an intent `NOT WRITTEN` when it has no line and say why. A formula can draw the stance or start turning the hips before the strike. A reach then places the contact that must be exact. Name both layers next to the lines that carry the intent.

### A straight punch to a place measured at contact

For the library cross, write `A_Cross = $Strike(of=$Cross, point=$RearFist, guard=2)` in `build { }`.
It plays guard, load, start, contact, follow-through and home. Set `drive=`, `through=`, `snap=` or
`distance=` on that line. A target already declared as `$Bag` goes on the same call as `to=$Bag`.
For a left-hand jab that carries through the contact, start with the [four drawn poses](HUMAN-THROW-AND-STRIKE.md#a-jab-from-four-drawn-poses).

A jab or a cross meets its target just short of full extension and finishes straightening through it. A light tap stops on the target.

The hips start to turn in `Drive` before the right arm extends. The left wrist stays outside the cheek. The right
knuckles touch a point one fist's reach forward of the right shoulder as it stands in `Hit`. The head looks at
that same point in `Hit`. In `Through`, the knuckles continue forward and the elbow straightens further.

`in=$Hit` measures the shoulder once, after the step's presets, formulas, FK lines and any aims on the bones that
carry the shoulder. The measurement comes before reaches, plants, balance and collision. The point stays fixed
in character directions for the clip. The head can look at that point
because its aim leaves the shoulder where it was measured. An aim on a bone that carries the shoulder cannot
depend on the same point. The build names that cycle.

The build reports the point and its landmark, which aims it used before and after measuring, and how far the
landmark ended from where it was measured. Use the step label when a pose appears more than once. The percentage
here uses the rig's shoulder-to-wrist length, plus the extra distance to the knuckles.

```gcmove
gcmove 1 character:/Game/GraphCodeExamples/MetaHumanStrike_20261025/BP_StrikeStage part:Body worn:SkeletalMesh
         ik_rig:/Game/GraphCodeExamples/Fight_20261124/IKR_FighterBody
         controls:/Game/GraphCodeExamples/Fight_20261124/FighterBody
         physics_asset:/Game/GraphCodeExamples/MetaHumanBody_20261009/PHAT_ClothedReferenceBody
         presets:/GraphCodeMove/Presets/Human/HumanBody
         into:/Game/Animations/Examples fps:30
build {
  A_ContactPunchThrough = $PunchScopeClip
}
PracticeFloor = ground(z=0.85)
Target = point(bone=upperarm_r, at=(forward=112%), of=arm_r_limb, in=$Hit)
Knuckles = point(bone=middle_01_r)
FollowPoint = point(bone=upperarm_r, at=(forward=115%), of=arm_r_limb, in=$Through)
LeadWrist = point(bone=hand_l)
RearWrist = point(bone=hand_r)
RearCheek = point(bone=head, at=(forward=16, right=18, down=8))
LeadCheek = point(bone=head, at=(forward=18, left=16, down=7))

# The drive turns the hips toward the target, shifts the stance, and raises the rear heel.
DriveStance = pose(drive=0) {
  $Stance(forward_l=0.3, forward_r=-0.25, out_l=0.35, out_r=0.35, turnout_r=30, knees=27,
          weight_side=0.1, weight_fore=-0.07+0.57*$drive, turn=25-17*$drive, heel_r=4+10*$drive)
  $Back(lean=4+4*$drive)
}

# 1. The hips and chest are turned away from the target, over two bent knees.
#    The left foot leads, the right heel is up, and the rear toes face out.
# 2. Left wrist holds outside the cheek; left shoulder, elbow and forearm
#    carry it. The right wrist is just outside the other cheek, with elbow below.
# 3. Head, gaze and chin face ahead. NOT WRITTEN: the example leaves the head at its reference.
Ready = pose(from=reference) {
  # 1. The stance gives the feet, knees, chest and pelvis their starting places.
  $DriveStance(drive=0)
  # 2. The lead wrist holds on the clip. Give the rear wrist this key's cheek place.
  reach(arm_r_limb, from=$RearWrist, to=$RearCheek) [key]
}

# 13. Before the fist drives, the chest and pelvis turn part way forward.
#     The left knee takes the weight, both feet keep their contacts, and
#     the guard and head keep the Ready key's intent.
Drive = pose(from=reference) {
  # 13.
  $DriveStance(drive=0.65)
  reach(arm_r_limb, from=$RearWrist, to=$RearCheek) [key]
}

# 4. The pelvis and chest turn toward the target. The lead knee takes more
#    of the stance; the left sole stays and the rear foot rolls on its toes.
# 5. Right knuckles meet the target. The right shoulder, elbow and forearm
#    carry the fist there; left wrist stays outside the cheek.
# 6. The head looks at the same fixed target the knuckles reach.
Hit = pose(from=reference) {
  # 4. The stance draws the weight shift and the rear heel rise.
  $DriveStance(drive=1)
  # 6. The gaze happens in Hit, after its shoulder position has been read.
  $Head(look_at=$Target)
  # 5. This reach belongs to Hit. The left wrist has its own whole-clip line.
  reach(arm_r_limb, from=$Knuckles, to=$Target) [key]
}

# 7. The knuckles continue beyond the target as the elbow straightens.
Through = pose(from=reference) {
  $DriveStance(drive=1)
  $Head(look_at=$Target)
  reach(arm_r_limb, from=$Knuckles, to=$FollowPoint) [key]
}

# 7. Play the contact and follow-through before returning to Ready.
# 8. The left wrist stays beside the cheek and the lead sole stays on the floor.
# 9. The rear foot rolls on its grounded contacts as the heel rises and returns.
# 10. The right fist leaves the target and returns outside the torso.
# 11. Both hands stay closed as the arm moves.
Keys = pose(steps) { $Ready, $Drive, $Hit, $Through, $Ready }
PunchScopeClip = clip(frames=18) {
  # 7 and 10. Play the drive and hit before returning to Ready.
  $Keys [accel=(300%, 300%, 200%, 75%), point=$Knuckles, strike=$Hit, seconds=0.2, to=$Hit]
  # 11. Use the hand's curl formula for both fists.
  $Hand(curl=0.5, left=true, right=true)
  # 8. Reach and plant are continuous here.
  reach(arm_l_limb, from=$LeadWrist, to=$LeadCheek)
  plant(leg_l_limb, on=$PracticeFloor, roll=(Heel_L, Ball_L, Toe_L))
  # 9. Keep the right foot's active contact seated while it rolls.
  plant(leg_r_limb, on=$PracticeFloor, roll=(Heel_R, Ball_R, Toe_R))
  # 10. Keep the return path out of the body between the keys.
  collision(self)
}
```

The clip asks the knuckles to arrive at `Hit` in 0.2 seconds, with more effort on the way in than on the return.
Check the attained time in the receipt. With `gc_apply brief:true`, the reach facts give the knuckle miss, arm
extension and inside elbow angle. [Timing a named pose](MOVE-PARAMETRIC-POSES.md#a-time-to-a-named-pose)

For “keep the knuckles a fist's reach ahead of the moving shoulder”, use
`point(bone=upperarm_r, at=(forward=112%), of=arm_r_limb, facing=character)`. The point follows the shoulder's
position through the clip and keeps the character's forward direction.

### A carried point aimed at a fixed mark

For a bent arm carried by a turn about up, place the target where the fist's arc can pass through it. Read the
aim's bearing, height and distance from the turn axis. The turn can align the bearing while the target stays
above the fist or beyond its arc. During a foot pivot, also check the lowest toe and heel against the floor.
The held point can meet its mark while another part of the same foot crosses the floor.

### A standing reach with the body joining

Hold a touch with both feet planted. The spine helps bring the named right middle-finger point, `$Fingertip`,
to the fixed counter mark. The `Touch` drawing is used twice, so `in=$AtCounter` names the first step by its label.
The two names in `balance(over=)` match the two plants.

```gcmove
gcmove 1 character:/Game/GraphCodeExamples/MetaHumanStrike_20261025/BP_StrikeStage part:Body worn:SkeletalMesh
         ik_rig:/Game/GraphCodeExamples/Fight_20261124/IKR_FighterBody
         controls:/Game/GraphCodeExamples/Fight_20261124/FighterBody
         physics_asset:/Game/GraphCodeExamples/MetaHumanBody_20261009/PHAT_ClothedReferenceBody
         presets:/GraphCodeMove/Presets/Human/HumanBody
         into:/Game/Animations/Examples fps:30
build {
  A_StandingReachHeld = $ReachAtCounter
}
PracticeFloor = ground(z=0.85)
Fingertip = point(bone=middle_03_r)
CounterPoint = point(bone=upperarm_r, at=(forward=53, left=7, down=14), in=$AtCounter)
FrontOfSupport = point(at=(forward=9))
ReachTrunk = bones(spine_01, spine_02, spine_03, spine_04, spine_05)

# 1. Draw the standing shoulders and soften both knees.
Touch = pose(from=reference) {
  $Stance(knees=18)
}

# 2. Mark the first instance of Touch as the measurement, then hold the same pose.
TouchKeys = pose(steps) { AtCounter: $Touch, HoldAtCounter: $Touch }
ReachAtCounter = clip(frames=1) {
  $TouchKeys
  # 3. Place the right middle-finger contact with help from the trunk.
  reach(arm_r_limb, from=$Fingertip, to=$CounterPoint, support=$ReachTrunk) [share=0.45]
  # 4. Keep both soles planted and the weight between them.
  plant(leg_l, on=$PracticeFloor)
  plant(leg_r, on=$PracticeFloor)
  balance(pelvis, over=(leg_l, leg_r), at=$FrontOfSupport, max=24, lower=10)
  collision(self)
}
```

### Shift, swing one foot, then come to rest

The one-step example below shows the
three parts on the fighter rig.

1. Draw the weight shift in its own pose with `$Stance(knees=6, weight_side=-0.9)`.
   Keep both feet planted while the body moves left.
2. In the swing pose, use `$Torso(feet=left, lean=0, knees=8)` for the standing side and
   `$LegReach(left=false, raise=22, reach=0.88, azimuth=0)` for the free right leg.
   The right plant falls to zero for the swing and returns afterward.
3. Draw heel first with `$Stance(forward_r=0.58, heel_r=-12, knees=6)`. Draw the sole flat in a
   separate settle pose using the same forward and outward foot placement. With `roll=`,
   the right plant can transfer from the heel to the sole as the pose settles.

```gcmove
RPlant = profile(0=1, 0.25=1, 0.35=0, 0.52=0, 0.6=1, 1=1)
StepClip = clip(frames=60) {
  $Keys
  plant(leg_l, on=$Floor, roll=(Heel_L, Ball_L, Toe_L))
  plant(leg_r, on=$Floor, roll=(Heel_R, Ball_R, Toe_R), weight=$RPlant)
  collision(self)
}
```

`$Keys` plays stand, shift, swing, heel, flat and still in order. The collision report flags the thighs during the swing. For solver-led weight transfer, read
[shifting before a foot lets go](MOVE-BALANCE.md#lifting-a-foot-lead).

To keep sideways clearance, set `out_r=` on the heel, flat and still stances. `forward_r=`
sets fore-aft placement. In the free swing, `LegReach(azimuth=0)` points straight forward from
the hip that has moved left. A positive `azimuth=` points the right ankle farther outward. `azimuth=15` clears the thigh overlap on the fighter rig. Read the ankle's lateral coordinate as it passes the support
foot as well as after it lands.
For an opposing arm swing, draw the left upper arm forward in the right-foot swing key with
`$UpperArm(raise=18, azimuth=0, right=false)`, then return it to `$Hang()` in the settle key.

Read the [guides for your activity](#what-your-clip-does-and-what-to-read-for-it) after this page. Use [GCRIG.md](GCRIG.md) for a rig and [GCSHAPE.md](GCSHAPE.md) for a shape.

Read this page, then every guide it lists for what your clip does, then the nearest shipped example,
**before the first line of the file**. Then ask the tool for each block you will use
(`gc_describe kind:"move" block:"<block>"`). Write in your plan which of them you read.

The guides hold the methods; skipping a step they state costs hours of tuning. When a step cannot be done with what you have (a bone, a contact, a range the rig lacks), fix the rig or the tool as [GCRIG.md](GCRIG.md) says; do not skip it or take a fallback.

## You want → write

Look here before writing a workaround or asking for new grammar. The last column is where the tool or a guide explains the spelling (`gc_describe kind:"move" block:"<block>"`); if the tool's help and a row disagree, the help is right.

Copy the limb names from the rig you are using. On the MetaHuman example rigs, `leg_l_limb` and `leg_r_limb` run from the hip joint to the ankle, while `arm_l_limb` and `arm_r_limb` run from the shoulder joint to the wrist. If you need the ball, palm or another point away from the end, name that contact or frame explicitly. Read the chain and its contacts from the rig before copying a hold.

A bare plant on an ankle-ending chain asks for the ankle as its point. On these MetaHuman rigs, `plant(leg_l, on=$Floor)` uses the rig's sole hold for a support foot whose heel stays down. Use `roll=` when the pose is meant to lift the heel and transfer the hold from the heel to the ball and toes.

```gcmove
plant(leg_l, on=$Floor, roll=(Heel_L, Ball_L, Toe_L))
plant(leg_r, on=$Floor, roll=(Heel_R, Ball_R, Toe_R))
```

| You want | Write | Ask or read |
|---|---|---|
| a planted foot or hand to let go smoothly, not snap off the floor | `plant(<chain>, on=$Floor, weight=$Profile)`; the weight is a profile (0 to 1), and one that falls to 0 over the frames you choose is the release ramp | `block:"constraints"`; [ANIMATION.md](ANIMATION.md) ("bringing its weight to zero") |
| step in and plant the foot at the new spot | Give `plant(leg_l, on=$Floor, weight=$LeadPlant)` a profile that falls to zero. Draw the new foothold in the next key while the hold is off, then raise the weight to capture it. Use `balance(pelvis, over=(leg_l, leg_r), step=(leg_l))` to let balance choose a step on that foot. | [MOVE-BALANCE.md](MOVE-BALANCE.md#lifting-a-foot-lead) |
| turn the hips while the lead foot pivots on its ball | Draw the turn and the heel lift in the pose, and say where the foot stood before it turned: `$Stance(turnout_l=-30, stance_turnout_l=0, heel_l=18)`. Keep `stance_turnout_l` at the turnout the foot first stood at in every pose and draw the turn with `turnout_l` (the knees, hips and weight change as the move needs): the foot then turns on its ball and the ball stays where the stance put it; without it the foot turns about its ankle and the ball swings. Hold it with `plant(leg_l, on=$Floor, roll=(Heel_L, Ball_L), pivot=(on=Ball_L))`: the roll holds its LOWEST listed point, and the pivot lets the heading turn while Ball_L is that point (it does not choose the ball), so draw the heel high enough for the ball to become the held point and keep that knee soft. Keep `forward_l`, `out_l` and `stance_turnout_l` the same while the foot stays on its mark; for the rear foot use `stance_turnout_r`, `turnout_r`, `heel_r` and `pivot=(on=Ball_R)`. List the heel and the ball only (with the toe listed the foot can stand on its toe tip), and check the held point and the foot heading in the build. | `block:"constraints"`; check the held point and the foot heading |
| the rear foot to roll while the lead foot stays flat | With the right foot back, write `plant(leg_l, on=$Floor)` for the lead foot and `plant(leg_r, on=$Floor, roll=(Heel_R, Ball_R, Toe_R))` for the rear. `Heel_R` is the heel contact, `Ball_R` is under the ball of the foot, and `Toe_R` is at the toe tip. Use the contact names declared for that foot in your rig. When a plant without `drive=` changes contacts, it takes the new contact's horizontal position from the previous solved sample when available and puts it on the floor. Check the ankle trail through the change. | `block:"constraints"` and the rig's `contacts` block |
| lift the heel of a planted foot | Draw the heel angle with `heel_r=` on `$Stance` or `$Torso` and use a rolling plant on that foot. Give the leg a knee bend with `knees=` so the foot can roll as the heel rises. `knee_out_r=` sets the knee's direction. | [Read your own measurements](#read-your-own-measurements) |
| the ankle and ball of one foot to stay on their marks | A declared three-bone limb can take two reaches with one shared endpoint. Place the ankle with one reach and use a `from=` frame on the ball for the other. The solve gives the ankle priority and reports a ball miss if it cannot meet both marks. | `block:"constraints"` and [door foot holds](HUMAN-DOORS-AND-DEVICES.md#a-door-the-hand-opens) |
| a hand to arrive on a place and stay there | `reach(<chain>, to=$Frame, weight=…)` with the place in the body's words, `point(at=(forward=…, up=…))` | `block:"places"`; [HUMAN-GRASP-AND-REACH.md](HUMAN-GRASP-AND-REACH.md) |
| the weight to move over a place, or onto the staying foot before the other lifts | `balance(pelvis, over=(leg_l, leg_r), at=$Place)`. Use the names from the `plant()` lines in `over=`. With neither `weight=` nor `at=`, it shifts the weight `lead=` seconds ahead of the lift. | `block:"balance"`; [MOVE-BALANCE.md](MOVE-BALANCE.md) |
| arrive at a point beyond the arm's span | In the touch pose write `reach(arm_r_limb, from=$Fingertip, to=$Spot, support=$Trunk) [share=1, key]`. Write both plants and balance on the clip. Read the touch pose's reach fact for its fingertip miss. | [Worked standing reach](HUMAN-GRASP-AND-REACH.md#the-body-joins-a-reach) |
| put more weight toward the toes | Raise the stance's `weight_fore=`, for example `$Stance(weight_fore=0.3)`. It moves the stance toward the balls of the feet using the rig's support length. The range is −1 to 1. Use `balance()` when you need a measured centre-of-mass result. | [HUMAN-PRESET-ANIMATION.md](HUMAN-PRESET-ANIMATION.md); [MOVE-BALANCE.md](MOVE-BALANCE.md) |
| a walk, swing or kick timed by how fast a joint travels | `travel(<bone>, velocity=…)` over key poses, plants written inside them | [WALK-AND-RUN.md](WALK-AND-RUN.md) section 6a; `block:"poses"` |
| a grip carried from one clip into the next | `pose(source=/Game/…/A_Grab)`: that built clip's last frame, so the next clip starts holding | `block:"poses"`; [HANDS.md](HANDS.md) |
| a stride, a swing or any clip played several times | `clip(from=$Walk, repeat=4) { }` | `block:"clips"` |
| a take (from video or a generator) played faster or slower part by part, held, played back or a stretch of it cut out | `clip(source=<take>, seconds=(frame(42)=0.3, frame(57)=(speed=250%, pace=Preset.Flat), frame(57)=0.06, 100%=0))`: each stretch named by the moment it ends, as filmed, and its seconds, `(speed=N%)` or `(arrive=Ns)`; the same moment again holds, an earlier one plays back, `0` cuts | `block:"clips"`; [MOTION-FROM-VIDEO.md](MOTION-FROM-VIDEO.md#play-a-take-faster-part-by-part-and-turn-it-to-face) |
| a take turned to face the opponent (or forward) at a moment, or by a set angle | in the clip's braces `aim(root, point=$Tip, at=$Opponent, about=up) [key=frame(44)]`, or `aim(root, toward=(forward, right=35), about=up) [key=frame(0)]`; `[key=]` names the take's moment the turn is measured at | `block:"clips"`; [MOTION-FROM-VIDEO.md](MOTION-FROM-VIDEO.md#play-a-take-faster-part-by-part-and-turn-it-to-face) |
| one bone of a pose set whatever the presets or an aim give it (a bone override), or a key written again as preset values | `swing(upperarm_r, at=(fold=61.3, side=-59.2, twist=-37.5))` replaces the bone's readings (a plant or a reach still holds on its chain); a key as preset values: measure it, a pose with `source=` and `reading()`/`point()`/`note()`, and write the values into the library's presets | [MOVE-PARAMETRIC-POSES.md](MOVE-PARAMETRIC-POSES.md) part 6 |
| a pose or clip with values that can be changed where it is used (one lean, used at 20 and at 45) | declare each value in the parentheses, `Back = pose(lean=0.0) { swing(spine_01, axis=fold, by=$lean) }`, read it as `$lean`, and call `$Back(lean=45)`; `$Back` alone is the defaults | `block:"poses"`; [POSES.md](POSES.md#a-pose-with-values) |
| a held prop let go into physics | `detach($Prop, at=) [physics]` | `block:"objects"` |
| the hand opening after it lets go | `detach($Prop, at=, open=$Fingers)` (only the bones it names open; none named, nothing moves) | `block:"objects"` |
| a smile, a blink or an open jaw | the FaceExpressions adapter and `drive(smile, by=$Smile)`; there is no expression verb | [FACE-EXPRESSIONS.md](FACE-EXPRESSIONS.md) |
| a shape the skin takes without bones (a breath, a throat puff) over the clip | the rig makes it in `morphs { }` and every morph is a control of its own name, so `drive(Breathe, by=$Breath)` with no adapter; a curve-only control takes weights below 0 and above 1 | `gc_describe kind:"rig" block:"morphs"`; [GCRIG.md](GCRIG.md) |
| to see the whole body's shape through a motion (do the hips and chest lead the hand?) | `gc_render` with `highlights:[{type:"ghosts", count:7}]` and an `at:`: the dressed figure at seven moments, blue before `at:` and orange after | [VALIDATION.md](VALIDATION.md#judge-a-clip-on-its-trails-and-its-graph) |
| an arm held in words: elbow out, forearm across, palm down | `aim(upperarm_r, toward=(forward, right=20))`, `aim(lowerarm_r, toward=(left, forward=30))`, `aim(hand_r, from=$Body.FistR, toward=(left, forward=30), up=down, relative=level(spine_05))`: no `from=` on the arm, the level chest's directions; the hand faces by the body map's measured frame | [ANIMATION.md](ANIMATION.md) (an arm in words) |
| a direction worked out in the file (a cut's plane, a palm's wipe, part of the way between two directions) | a name holds a direction: `Start = (forward, left=10, down=20)`, `Finish = (forward, left=55)`, `Plane = unit(cross($Start, $Finish))`; `turn($Start, around=$Plane, by=24)`; `angle($Start, $Finish)` is a number (also `len`, `dot`, `heading`, `rise`, `cos(t) * a + sin(t) * b`). They go to `toward=`, `up=` and `around=`, and read back with `note('label', <vector>, as=direction)`. Part of the way from a to b: `turn($a, around=unit(cross($a, $b)), by=t * angle($a, $b))`; cos/sin weights equal angles only when a and b are 90 degrees apart. Write the same `relative=` on every verb that uses the values. A pose can take the angle: `Wipe = pose(past=0.0) { aim($ArmL, from=$Palm, toward=turn($Start, around=$Plane, by=$past), up=turn($Start, around=$Plane, by=$past + 90), relative=character) }` | [MOVE-AUTHORING-LOOP.md](MOVE-AUTHORING-LOOP.md#the-steps-in-order-how-every-joint-lands-where-the-sentences-say) step 3 |
| the hand's or foot's direction and facing held, with the elbow or knee chosen for me | `aim($ArmL, from=$Palm, toward=..., up=..., relative=character)` with `ArmL = bones(upperarm_l, lowerarm_l)` and `Palm = frame(bone=hand_l, toward=+X, up=+Z)`, and nothing else aiming either bone: the build chooses where the upper arm (thigh) points so the frame is held and every joint is in range, and its note says where, the forearm's twist, the elbow's angle and the closest each joint comes to a stop. Your own `aim(upperarm_l, ...)` beside it switches the choice off, and the upper arm stands where you wrote it. The choice is for the joints' room: it does not look at the body, so check the key is clear, and for a held blade in a cut write the elbow yourself (the sword slash row below). A place for the hand: `reach(arm3_l, from=$PalmAt, to=$Place)` on the same limb, or at a contact `shift(pelvis, from=$PalmAt, to=$Mark, frame=character)`. Where no direction holds the frame in range it says WARNING and the `up=` turn that would | [MOVE-AUTHORING-LOOP.md](MOVE-AUTHORING-LOOP.md#the-steps-in-order-how-every-joint-lands-where-the-sentences-say) step 4 |
| leave an arm hanging relaxed | Use HumanBody's `$Hang()` for both arms, `$Hang(right=false)` for just the left, or `$Hang(left=false)` for just the right. An active reach still places its arm. | [HUMAN-PRESET-ANIMATION.md](HUMAN-PRESET-ANIMATION.md) |
| the left shoulder forward, the chest a third of the way side-on | Declare `Shoulders = frame(bone=upperarm_l, toward=upperarm_r)` and `Chest = bones(spine_01, spine_02, spine_03, spine_04, spine_05)`. In the pose, write `aim($Chest, from=$Shoulders, toward=(right, back=30))`. The build compares the final shoulder-to-shoulder heading with the request. To face the hips, use `HipFront = frame(bone=pelvis, toward=forward)` and `aim(pelvis, from=$HipFront, toward=(forward, right=30))`. | `block:"places"` and `block:"constraints"` |
| turn the hips toward the target and carry the shoulders past them | Use HumanFight's `$Torso(turn=40, twist=0)` in the guard and `$Torso(turn=5, twist=15)` at contact, mirrored as needed for the stance. `turn=` sets the hips and `twist=` the shoulders' turn on top of them. Use `stagger=($StrikeHips=40ms)` on the timed list to start the declared hips group earlier. | Read the build's pelvis-twist and part-clock lines, and the shoulder heading. |
| the hand at its mark and the elbow down by the ribs | Define an upper-arm frame along the rig's upper arm, for example `UpperAlong = frame(bone=upperarm_r, toward=-X, up=Z)`. Put `aim(upperarm_r, from=$UpperAlong, at=$ElbowSide)` beside `reach(arm_r_limb, to=$Hand)`. The reach chooses the elbow nearest the aim while placing the hand. Include `from=` here. A direction aim without it can be silently lost beside the reach. | `block:"constraints"` and the rig's upper-arm axes |
| gaze at a named place or along a direction | `$Head(look_at=$Place)` in HumanBody, or `aim($Look, from=$Face, at=$Place)` for a named place; `aim($Look, from=$Face, toward=forward)` for a direction. The EYES on a place, the head as the body clip has it: `aim($Gaze, at=$Place)` in a part:Face clip ([FACE-EXPRESSIONS.md](FACE-EXPRESSIONS.md#point-the-eyes-at-a-place)) | `block:"constraints"` |
| the body brought so a point it carries meets a place (the knuckles to a jaw) | `shift(pelvis, from=$Knuckle, to=$Jaw, frame=character)`, `rise=1` to take the height too | [ANIMATION.md](ANIMATION.md) |
| the body turns to bring an already bent arm around to the mark | Draw the arm in the chest's frame, then `aim($Trunk, point=$Fist, at=$Target, about=up)`. The turn carries the drawn arm to the target bearing. For a hand that should find the mark by moving its own joints, `reach(arm_l_limb, from=$Fist, to=$Target, support=$Trunk) [share=1]` turns the support and solves a new arm shape. | [A carried point aimed at a fixed mark](#a-carried-point-aimed-at-a-fixed-mark); `block:"constraints"` |
| to know whether a pose is comfortable and the eyes see past the arms | nothing to write: the description's `comfort:` and `sight to` lines; `everyday=` in the rig marks a motion past everyday use | [ANIMATION.md](ANIMATION.md#comfort-and-sight-under-each-key) |
| to check a pose without a picture (which way the arm points, the elbow, the palm, where the hand is against the head) | nothing to write: the build describes every clip under its change line, in toward='s words | [ANIMATION.md](ANIMATION.md#every-clip-is-described-first) |
| read a turn, height or distance from the pose you built | Add `note('what to report', expression, source=$Clip, at=0.2s)` after the clip. Use `heading()` on a direction, `point()` for position, `dist()` for distance, and `reading(pelvis, twist)` for a rig joint reading. `[readings=(0,last)]` on the build line prints both poses. | [Read your own measurements](#read-your-own-measurements) |
| to keep the arms and hands out of the torso and the shirt | `collision(self)` in the clip (the fight presets write it); then read the build's FIRST line: `-- NOT CLEAR OF THE BODY ...` says which frames, which parts, how deep, and what would let the fit finish | [ANIMATION.md](ANIMATION.md#a-clip-that-goes-into-itself-is-said-first) |
| to see whether a motion is smooth or jerky | the build's kinematics note, then `gc_render` with a `trails` highlight and `graph:true` | [VALIDATION.md](VALIDATION.md#judge-a-clip-on-its-trails-and-its-graph) |
| two physics bodies (a wheel and its chassis, a held thing and a hand) to ignore each other at runtime | `collision_pairs { A\|B = disabled }` on the `physics_asset`, or the body setup's collision response. Do not rely on `DefaultInstance.CollisionEnabled` on a skeletal body: Unreal takes a skeletal body's response from its body setup and the component | `gc_describe kind:"physics_asset" block:"collision_pairs"`; [MOVE-PHYSICS.md](MOVE-PHYSICS.md) |
| a chain kept clear of a surface for the whole clip (clearance above a sill, a table, the floor) | a clip line `collision(self, $Surface)` after the poses, with `Surface = surface(mesh=/Game/..., at=, rotate=, scale=)` or `ground(z=)`: it is checked over the whole clip, between keys too, and slides what overlaps out by the least joint turn. Frame 0 must start clear. What the fit may turn round, swing or slide out of the body (a limb stuck inside at the start, a planted chain's bones) is only what `turn=` names, bones, a `bones()` group or a list of them, and `rise=` names the bone that rises where a planted chain cannot get out: `collision(self, turn=($ArmR, $LegL), rise=pelvis)`; nothing named, nothing is turned, slid or raised, and the build says what stays inside. `pose(collision=$Floor)` stops where it first touches instead. There is no margin word; ground allows no allowance | `block:"constraints"` |
| a firm sword (or any handle) grip in minutes: the seat, the open hand, the fist, the thumb across | paste [Examples/SwordGrip/SwordGrip.gcmove](../Examples/SwordGrip/SwordGrip.gcmove) (`$SwordSeat`, `$SwordOpen`, `$SwordFist`, `$SwordThumb`, then `collision(self, $Grip)` last); the recipe, rig lines and pitfalls: [HOLDING-A-SWORD.md](HOLDING-A-SWORD.md) |
| both hands on one held thing (a rifle, a sword) | no single two-hand word: `attach($Gun, to=palm_grip_l)`, the support place as a `frame(socket=$Gun.<Socket>, toward=, up=)` and on RifleMan, `reach(arm_L, from=$Palm, to=$Guard)` | [HANDS.md](HANDS.md) ("a rifle in both hands"); `block:"places"` |
| an arm's elbow and hand where a reach puts them, but the upper arm rolled your way (which of its roll and the forearm's twist takes the turn) | `reach(sword3_r, to=$SlashHand, upper_roll=-24.3)`: the upper arm held at that roll, as `[readings]` print its twist; the forearm's twist takes the rest, or, on an elbow that twists past a quarter turn (its roll goes with where the elbow is), the elbow goes round to the swivel that gives that roll, the hand's place kept. Without it the limb chooses. The build says what it held and what the limb alone took; -180 to 180 only (else refused), and where the word cannot act (a forearm held at a written angle, a chain that is not a three-joint limb) the build says it is not used | `block:"constraints"` |
| a palm that faces a direction, or a forearm that rolls | a hand's facing is a frame, `frame(socket=..., toward=, up=)` or `frame(at=, toward=, up=)`, reached with `reach(<chain>, to=$Frame)`; a roll is `swing(<bone>, axis=twist, by=<degrees>)`. There is no pronate or supinate word | `block:"places"`; [HUMAN-JOINT-RANGES.md](HUMAN-JOINT-RANGES.md) |
| follow-through, overlap or lag along a chain | `follow=auto` (or `follow=proximal`) on `swing(...)`: larger contributions lead smaller ones and the delays spread over a share of the duration. A counter-swing and a lead or lag are `[share=]` and `[phase=]` | `block:"constraints"`; [NATURAL-MOVEMENT.md](NATURAL-MOVEMENT.md) |
| a cut or strike whose tip is fastest at the contact | `Tip = point(bone=, at=(x, y, z))`, then `$Cut [accel=66%, pace=(0.3, 0.3, 1, 0.5, 0.5), point=$Tip, strike=$Contact]` on a five-pose travel; the build notes say when and how fast the point is fastest and how far the limb is extended then | [POSES.md](POSES.md#a-strike-name-the-point-and-the-pose-it-lands-on); [HUMAN-THROW-AND-STRIKE.md](HUMAN-THROW-AND-STRIKE.md) |
| the hips lead the chest into a strike, then the arm comes through | On the timed list, beside `strike=`, write `stagger=($Pelvis=0.2, $Spine=0.1, arm_l=-0.2)`. Name a `bones()` group or a rig chain. Positive shares play a part earlier on the way to Contact and negative shares play it later. If a part turns back within the stretch, the build can drop the stagger and names the part. Add a key at its reversal. For a bent arm that rides the chest, leave the arm out of `stagger=`. | [POSES.md](POSES.md); the build notes "turn tops along $Fist's path" and "each part on its own clock" |
| a pose shown and held for a stated time before the next stretch (a strike held at full reach, then the return) | `stops=($Reach=0.2)` on a travel with an effort per stretch, `[effort=(100%, 40%), stops=($Reach=0.2)]`: the whole body at rest at that pose for 0.2 s, then the next stretch starts from rest; `stops=($Reach)` alone is a momentary rest | the build's note "holds at $Reach for"; `block:"poses"` |
| a straight strike whose fist travels a line in the room while the chest turns and carries the shoulder (a cross, a jab) | `path=(arm_r: straight)` on the travel, `[effort=(100%, 40%), path=(arm_r: straight)]`: the fist is where the line between its places (the character's frame) meets the arm's reach about the moving shoulder; the elbow's fold joins as `path=spline` joins it. Not for a hook: a path square to the arm runs fast along it | the build's note "path=straight", and its note where the line did not come to the reach; trails seen from above |
| a pose-based human action (strike, slash, wave, reach, gesture) from the shipped presets (first route for an action without a held blade, when a generator is set up: [GENERATED-MOTION.md](GENERATED-MOTION.md); a sword slash is always this route) | the `presets:/GraphCodeMove/Presets/Human/HumanBody` header, two or three looked-at poses, one effort across, the graph as the gate, then the pose tab | [HUMAN-PRESET-ANIMATION.md](HUMAN-PRESET-ANIMATION.md); [MOVE-PARAMETRIC-POSES.md](MOVE-PARAMETRIC-POSES.md) |
| a hand or an aim that follows a moving thing | name a point or frame on that thing's bone or socket, `point(socket=$Gun.Trigger)` or `frame(socket=...)`; a named point follows its animated pose at every sample | `block:"places"` |
| a sword slash: a wind-up, a cut through a target, an end | a keys file of two one-frame keys (the hand's place, `[share=]`, plants, `balance(at=)`, the head on the target), then a cut file: `pose(steps)` of the built keys on `[clock=blade_r]`, `travel(blade_r, ..., path=trailing, trail=X)`, the target as `reach(sword3_r, from=$Cutting, to=$Target)` with `Cutting` a point on the blade bone With the contact held on a mark (a `shift(..., to=$Mark)` beside the travel), a trailing cut currently builds slow, so leave the mark out for a full-speed cut. | `block:"constraints"`; [HUMAN-THROW-AND-STRIKE.md](HUMAN-THROW-AND-STRIKE.md#a-cut-with-a-held-blade) (the short form) |
| one word (`drive=0.9`) given once for every key of a motion | on the use, `all.drive=0.9`: every call below that declares `drive` takes it, a key's own value wins, `all.Cross.drive=` narrows it to one preset, a preset's `words=(drive, commit)` lets a bare `drive=0.9` do it; a word nothing below declares is refused with the declared ones listed, and a note per key says where its value came from | [MOVE-PARAMETRIC-POSES.md](MOVE-PARAMETRIC-POSES.md#words-written-once-a-preset-named-by-a-value-a-place-with-a-word-in-it) |
| one motion written for a family of presets (any punch, any kick) | a value that holds a pose, `AnyPunch = pose(of=$Cross, load=0) { $of(load=$load) }`, called `$AnyPunch(of=$Hook)` | the same section |
| a place with a word in it, handed in a call | `$Reach(to=point(bone=head, at=(forward=12, down=$below)))` | the same section |
| a step of a pose list named for `strike=`, `to=`, `stops=`, `through=` | its label, `Hit: $Cross(drive=$d)`, then `strike=$Hit` | the same section |
| a clip built with no `Name =` before it | `build { $Cross }` makes the asset `A_Cross` (a clip already named `A_Walk` keeps that name); `[modifiers]` and `$Cross(load=1)` work too | `block:"build"` |
| the hand to stay at a place through every key | the same `reach(arm_l_limb, to=$GloveL)` written in each key is ONE hold (same chain, `from=` and place); a different place on that chain is refused | [HUMAN-GRASP-AND-REACH.md](HUMAN-GRASP-AND-REACH.md) |
| the strike to reach its contact at a stated time | `$Keys [accel=(300%, 300%, 75%), seconds=0.2, to=$Hit]`: the build says the effort it needed and how many times what the line writes; refused only where no effort meets the time | [MOVE-PARAMETRIC-POSES.md](MOVE-PARAMETRIC-POSES.md#a-time-to-a-named-pose) |
| place the contact a stated share of the arm's length ahead | `Target = point(bone=upperarm_r, at=(forward=…%), of=arm_r_limb, in=$Contact)`. Use the named step you measure. Its offset already uses character directions. The reach fact gives the final arm extension and inside elbow angle. | [A straight punch to a place measured at contact](#a-straight-punch-to-a-place-measured-at-contact) |
| a place a stated LENGTH ALONG A DIRECTION you worked out (a cut's plane, the line to a target) | `EndGrip = point(bone=upperarm_r, at=62 * $Along, facing=character)` is 62 cm from the shoulder along `$Along`; `$Along * 62` is the same. As a share of a limb laid straight: `at=97% * $Along, of=sword3_r` (a named place only; a share with no `of=` is refused). Offsets add in the place's one frame: `at=(up=5) + 62 * $Along`. `$Along` is any direction value: written `(forward, left=35, down=17)`, a name, `turn($Hit, around=$Normal, by=$EndArm)`. A number alone, or a direction with no length, is refused by name. The place's note says what was made: `$EndGrip: 62.3 cm along (back, right=56.8, up=35.8) from upperarm_r: back 27.7, right 42.3, up 36.5`. | `block:"places"` |
| a named number below zero in a sum | `CoilHips = -50`, then `$CoilHips + $share * ($EndHips - $CoilHips)` works: a named negative number is a number. | `block:"values"` |
| a fixed mark whose height comes from a second landmark | `Jaw = point(bone=pelvis, at=(forward=95), in=$Guard, level=$GuardChin)` sets the mark 95 cm ahead of the guard pelvis at the height of `GuardChin`. Declare `GuardChin` with `in=` in the same clip. `level=` supplies the whole height, so keep any vertical offset at zero and keep the height references free of cycles. | `block:"places"` and [A chin or jaw to aim at](HUMAN-THROW-AND-STRIKE.md#how-to-author-it-in-graphcode) |
| make an effort-timed move last 1.5 seconds | Name its final step, for example `Done: $Home`, and write `seconds=1.5, to=$Done` on the timed pose list. `clip(frames=…)` supplies the frame count for an untimed clip. The effort clock determines the length when used. For a hold on the way, add `stops=($AtCounter=0.4)` to rest at that step for 0.4 seconds. | [POSES.md](POSES.md); compare the requested and reached times in the build |
| a place that stays in the room, and one that rides the body | no `bone=`: the character's own frame, its absolute front, not turned by the chest, `Target = point(at=(forward=95, up=150))`; with `bone=` it rides that bone, `point(bone=head, at=(forward=10, down=10))` is a glove at the chin | `block:"places"`; [HUMAN-GRASP-AND-REACH.md](HUMAN-GRASP-AND-REACH.md) |
| where a fact goes: on the clip, or in a key | [Put each fact where it holds](#put-each-fact-where-it-holds); `reach(...) [key]` solves the placement into its pose and leaves it out of the live list | the same section |

Four rules an author keeps hitting: (1) outputs go inside `build { }`, one line each, and every definition (place, pose, clip, preset) goes after it; a definition inside it is refused as "not a build line". (2) A balance is written once, on the clip; a second one is refused. (3) A definition of your file with a library entry's name stands over the library's and breaks every library line that calls that name; give yours another name. (4) A reach with `[share=]` needs `support=` naming the bones the share turns, `reach(sword3_r, to=$Hand, support=$Trunk) [share=0.4]` with `Trunk = bones(spine_01, spine_02, spine_03, spine_04, spine_05)`; without it the build refuses ([the body joins a reach](HUMAN-GRASP-AND-REACH.md#the-body-joins-a-reach)).

Three things the build does that look like faults and are not:

- **The clip is stored at twice the fps you wrote.** When a joint limit or a collision dip between two keys
  needs in-between samples, the build doubles the stored rate (at most twice for a dip) and says so:
  `WARNING joint limit: … bake rate increased from N to M fps`. Duration and arrival times are unchanged,
  and the build notes name both the stored and the authored frame. Do not re-time the clip to "fix" it.
- **A held limit that is released changes speed.** A joint asked on past a stop stays at the stop and does
  not ease into it, so the release shows a speed step. Fix the asked pose or the range; slower timing does
  not help ([ANIMATION.md](ANIMATION.md)).
- **A blade cannot roll 180° in the forearm.** The MetaHuman template's forearm turn (`twists=`) is
  ±90.6°, the anatomical stop ([HUMAN-JOINT-RANGES.md](HUMAN-JOINT-RANGES.md)). A roll beyond the stop needs a regrip part-way
  through the clip or a smaller roll; widening a stop that is already the anatomical figure breaks the
  pose rather than fixing it.

A shoulder's twist range can follow the arm's elevation, on a rig that says so with `twists_raised=` on that joint ([RIG.md](RIG.md) has the key). Move's solve, balance, collision's fit and the cut's build then read the range at the pose's own elevation, so a refusal about that joint at its stop names the stop at that elevation; a rig without the key keeps one range at every elevation.

**One designed pose at different amounts is one pose with values, not several retyped poses.** A `name=value` in `pose(...)` or
`clip(...)` that is not one of that kind's own settings is a value of yours with that default; the lines read it as `$name`, and a
caller sets it by name:

```gcmove
Back = pose(lean=0.0, round=0.0) {
  swing(spine_01, axis=fold, by=$lean * (1 - $round))
  swing(spine_03, axis=fold, by=$lean * $round)
}
Stance = clip(frames=1) {
  $Back(lean=45, round=0.8)
}
```

Arithmetic is read only in a value that a parameter was written into. The build notes name each use as the pose with its values,
`Back(lean=45, round=0.8)`. Ask the tool for the exact grammar and its limits (`gc_describe kind:"move" block:"poses"`), and read
[POSES.md](POSES.md#a-pose-with-values) before the first one.

Author key poses in words, then add constraints and timing. Start from the nearest shipped example.

## Read your own measurements

For selected clip times, put the notes after the clip. In this example its name is `$Motion` and contact is at `0.2s`. Define
`RearHeel` as a `point(bone=foot_r, at=…)` with the rig's heel offset in the foot bone's axes. Change the
floor height `0.85` to match your stage.

```gcmove
note('pelvis heading, degrees', heading(point(bone=pelvis, at=(forward=10), relative=pelvis) - point(bone=pelvis)), source=$Motion, at=0.2s)
note('left-to-right shoulder heading, degrees', heading(point(bone=upperarm_r) - point(bone=upperarm_l)), source=$Motion, at=0.2s)
note('rear heel above the floor, cm', dist(point(at=(up=0.85)), $RearHeel, up), source=$Motion, at=0.2s)
```

`heading()` measures degrees right or left of character forward. The shoulder line runs sideways when the
chest faces forward. Use `at=(first, 0.2s, last)` to compare the same measurement through the clip.
Use the contact time reported by the build when the clock reaches your pose at a different time.

A note reads a point declared with `in=$Step` at the same fixed position as a reach does. Write `source=$Clip`
to select the built clip whose step defines the mark. An unqualified note is ambiguous when built clips give the
point different positions. An attached point without `in=` still follows its bone or socket at the sample you read.

| You want | Write |
|---|---|
| Measure a named key where it plays in the clip | Put `note('elbow height, cm', dist(point(at=(up=0.85)), point(bone=lowerarm_l), up))` inside that pose with no `source=` or `at=`. A `pose(steps)` list reads it on the solved clip at each occurrence of the pose and prints the step and time. |

## Names already used by the human presets

Use distinct names for your own definitions, such as `MyGuard` or `RContact`. A definition named `Guard`
can replace the library's `Guard` in other preset calls. When you rename a step, update `in=`, `strike=`
and `to=` references to it. The build lists the available steps when the label in `in=` is missing.

<details>
<summary>HumanBody</summary>

`ArmReach`, `ArmReachAim`, `ArmReachElbow`, `Back`, `BackHinge`, `BackSide`, `Face`, `FastestAt`,
`FistL`, `FistR`, `Foot`, `FootAt`, `FootAtAimL`, `FootAtAimR`, `FootAtBend1`, `FootAtBend2`, `FootAtCalc1`,
`FootAtCalc2`, `FootAtLine1`, `FootAtLine2`, `FootL`, `FootR`, `Forearm`, `ForearmAim`, `ForearmAimPalm`,
`ForeL`, `ForeR`, `Hand`, `Hang`, `Head`, `HeadDir`, `Hips`, `LegReach`, `LegReachAim`, `LegReachKnee`,
`Look`, `LookH`, `LookL`, `Shin`, `ShinDir`, `ShinL`, `ShinR`, `Stance`, `Thigh`, `ThighDir`, `ThighL`,
`ThighR`, `ToesL`, `ToesR`, `UpperArm`, `UpperArmDir`, `UpperArmL`, `UpperArmR`.

</details>

<details>
<summary>HumanFight</summary>

`ArmAt`, `ArmHook`, `ArmStraight`, `ArmUpper`, `Block`, `Cross`, `Floor`, `FrontKick`, `Guard`, `GuardHand`,
`GuardR`, `GuardRS`, `HighKick`, `Hook`, `Jab`, `Kick`, `KickGuardL`, `KickGuardLS`, `KickGuardR`, `KickGuardRS`,
`KickLegL`, `KickLegR`, `KickTarget`, `KickWristL`, `KickWristR`, `LeadFist`, `LeadFistS`, `Punch`, `PunchBody`,
`PunchKey`, `PunchLook`, `PunchLookS`, `PunchV1`, `RearBall`, `RearBallS`, `RearFist`, `RearFistS`, `RearInstep`,
`RearInstepS`, `Roundhouse`, `StanceFeet`, `Strike`, `StrikeArms`, `StrikeHips`, `StrikeMoments`, `StrikeTrunk`,
`Torso`, `Uppercut`.

</details>

## Every `.gcmove`

| Read | For |
|---|---|
| [ANIMATION.md](ANIMATION.md), including [natural movement](ANIMATION.md#natural-movement-is-part-of-the-performance) | what each instruction does, profiles, poses, clips, constraints, effort timing and checking a clip |
| [ASSET-QUALITY.md](ASSET-QUALITY.md) | the bar a shipped animation is held to |
| [NATURAL-MOVEMENT.md](NATURAL-MOVEMENT.md) | effort timing (`accel=`, `velocity=`), the body joining an action (`[share=]`, `[clock=]`, `[phase=]`, `follow=`), so motion is not evenly interpolated keys |
| [Human movement](#human-movement) and [HUMAN-JOINT-RANGES.md](HUMAN-JOINT-RANGES.md) | anatomical angle conventions, evidence and joint limits |
| [VALIDATION.md](VALIDATION.md) | proving the result: renders from several sides, playback, and the build's own notes |

**Write places in the character’s directions.** A place is a landmark and distances in the body's
own directions: `point(at=(forward=145, up=135))` for the opponent, `point(bone=upperarm_r, at=(up=25, back=5),
relative=spine_05)` for "above and behind the right shoulder, as the chest faces", `frame(..., toward=(back, up=15))`
for "pointing back, a little up", and a bone points the same way: `aim(upperarm_r, from=$UpperArm, toward=(down, left=10))`. An aim turns exactly the bones it names: with `up=` too (a whole turn), `aim(hand_r, ...)` turns the hand alone, and for the arm to bring the turn from the shoulder name the arm, `aim($ArmR, from=$Blade, toward=forward, up=up)` with `ArmR = bones(upperarm_r, lowerarm_r, hand_r)`. Never compute a place, a facing or a joint angle outside the tool and paste the
numbers in: if the words cannot say what the pose needs, that is a gap in the tool to fix, not numbers to type
(`gc_describe kind:"move" block:"places"`). A hand's or foot's place does not say where the elbow or knee goes: say it with
an aim on the upper bone (`aim(thigh_r, from=$ThighR, toward=(forward, down=30))`, `ThighR = frame(bone=thigh_r,
toward=calf_r)`), and write that line from where the end is, so the two agree; the build's notes name the one that gave way. (When the end's direction and facing are held whole by one aim on the limb's two bones, `aim($ArmL, from=$Palm, toward=..., up=...)`, the build chooses the elbow or knee where you write no such aim, and says which; it chooses for the joints' room and does not look at the body, so a held blade in a cut has its elbow written.)

**A place that rides a bone, and a reach with `[share=]`.** `point(bone=upperarm_r, ...,
relative=spine_05)` RIDES the body: the place goes with that bone, so when the trunk or, with `balance`, the hips move, the hand's place
moves with them. A reach with `[share=]` and `balance(...)` builds with such a place, a bone of the trunk or of the pelvis
(`relative=pelvis`) alike; balance reads the place in the same pose it moves the body to. When the hand should stay where the
character stood at rest instead, write `relative=character`:
`point(bone=upperarm_r, at=(right=43%, up=60%, back=43%), of=sword3_r, relative=character)` is measured from where that
shoulder stands at rest, in the character's directions, and rides nothing (the note says "riding no bone"). So it does NOT follow a body the same pose turns, sinks or leans: for "the grip 28 cm left of the hips as they stand in this pose", write `facing=character` instead (`point(bone=pelvis, at=(left=28, forward=24, up=6), facing=character)`: the place goes with the posed bone and keeps the character's directions). The rest-measured place holds with both plants, `balance` and `reach(sword3_r, to=...) [share=0.4]` (`of=` is the chain the reach
moves). With no `relative=` at all, a place on a bone of the reaching
arm turns with the arm the reach is turning and the hand misses its mark: the build warns
("its place ... rides 'upperarm_r', which this reach itself turns ... Write relative=character on the place"). When using
`in=$AtSpot`, the point is measured in that step and its offset already uses character directions. Put the supported
reach in the touch pose with `[share=1, key]` to solve where the fingertip arrives with the trunk helping.

**Put the reach before balance when the pose must stand balanced.** The later line takes precedence. A reach after `balance` may put the hand on its target and leave the weight outside its support. A child clip's reach follows any balance inherited from its parent. Check the balance certificate in the build notes.

Use the reach bubble to check the available span and the arm's shape at your key. [The body joins a reach](HUMAN-GRASP-AND-REACH.md#the-body-joins-a-reach)

**Pose the keys before adding constraints or timing.**

1. **Plan every pose in writing first: sentences, then the numbers that follow from them**
   ([the authoring loop](MOVE-AUTHORING-LOOP.md), steps 3 and 4). Its intent (what it does in the performance); where EVERY part
   is: both hands, the held thing, the head and the gaze, the chest, the hips, each knee, ankle and foot; where the
   weight is and why (it leans forward or back by intent, it is not centred by default). Measure the body first (a
   `[readings]` dry run: segment lengths, footholds, how a held thing sits in the hand) and check each pose against the
   rig's ranges before code.
   Check the available reach after placing the weight. Use the rig’s joint ranges and its rest bend when reading a pose.
   [Strike guide](HUMAN-THROW-AND-STRIKE.md)
   **Check every pose of the motion in ONE pass, before the first key is built:** list each joint angle every pose needs
   and set it beside the rig's range (the character's file over the shared template). The shared ranges are an ordinary
   adult's, measured in a clinic; a fighter, thrower or dancer needs some widened with a sourced athlete value
   [Joint ranges](HUMAN-JOINT-RANGES.md) · [Rig authoring](GCRIG.md)
2. **Build the body from the ground up, and let the hand bring the held thing.** Footholds, legs, hips, trunk,
   shoulders, then each arm by where its end is and how its elbow hangs, as a formula of the pose's arguments (joint by
   joint only where no such word exists: upper arm, elbow, forearm turn); the held thing rides in the hand
   a held blade is declared, not read back. One grip for every pose (`$SwordArm(let_go=25)`), and the
   blade's direction and edge as `aim($ArmF, from=$Blade, toward=..., up=..., relative=...)`, with the elbow written before it
   (`aim(upperarm_r, toward=..., relative=...)`: left out, the build picks one by joint room and the forearm can end in the chest)
   (`ArmF` is the two arm bones without the hand, so the grip's wrist stays); the build works out the arm's roll, fold and
   turn, and names any joint that cannot hold it. `swing(hand_r, point=blade_r, ...) [last]` is not the way a key points a held
   blade: use that form. IK lands the hand or foot on its place, the last few centimetres. Leave no
   joint at its zero: a
   straight spine, square shoulders and locked elbows are what "stiff" looks like.
   The form and its worked example: [A held blade in a key pose](HUMAN-THROW-AND-STRIKE.md#a-held-blade-in-a-key-pose-declare-the-grip-the-blade-and-its-edge)
   [A cut with a held blade](HUMAN-THROW-AND-STRIKE.md#a-cut-with-a-held-blade)

   A key built around a reach can use `[share=]` with `support=`, the plants and `balance` to let the body join.
   Inspect the result before adding a joint line to change the pose. [The body joins a reach](HUMAN-GRASP-AND-REACH.md#the-body-joins-a-reach)
3. **When a pose needs what the rig lacks, change the rig, not the pose:** a fighter's range (a standing adult's
   shoulder cannot cock a sword over the shoulder), a chain that does not own the hips, a held wrist; cite the range
   ([GCRIG.md](GCRIG.md)).
4. **Render each pose from the front, the side and above, and read the build's notes** (a joint at its stop, a
   residual, a shortfall) before the next pose. This is a look at one pose, to see that it is right as a pose. Whether
   the motion works is decided only on its path (step 6).
5. **Then the middle.** The motion travels between those poses (`pose(source=)` keys; shape the end's path with the
   timed list's `path=` before adding an in-between, which adds a corner); speed by effort (hips first, the hand last) and constraints (plants, contacts, collision last) are
   added there. A walk's or a swing's speed can instead be a joint's own: `travel(root, velocity=0.4m/s)` over keys with the plants
   written inside them times the poses by distance and speed. Establish the body's travel with the object riding the hand,
   then add grip seating and held-part collision. [Movement timing](WALK-AND-RUN.md)
6. **Judge the motion on its trails.** Render the built clip with
   `highlights:[{type:"trails", of:[blade_r, hand_r, hand_l, pelvis, head]}]` to see its paths and timing.
   Add `graph:true` (or `"place"`, `"turn"`, `"joint"`, `"centre"`) to inspect jitter in velocity and acceleration.
   The graph marks changes in velocity and labels the affected frames.

   On `BP_StrikeStage`, the bag can hide the fist in the side view. Add `ignore:["Bag"]` to that view in `gc_render`.
   Use the Blueprint component's internal name. Ask `unreal_gc_render` for `help:"ignore", expanded:true` to check
   how the option applies across views.

## Human movement

Use one consistent dataset and angle convention for one character. Test each control's direction in a one-pose render before mapping a curve, then verify the built motion at playing speed and read every joint-limit warning. Use the [guide for the activity](#what-your-clip-does-and-what-to-read-for-it) for its measurements.

### Reading an angle

Anatomical ranges start from the anatomical position. Write the anatomical limits into `range=` in the rig. The build reports angles relative to the rig’s rest pose, so check its rest bend when reading a limit. A person moving under their own effort uses active ranges.

Clinical gait observations can measure the thigh against vertical. Laboratory models can measure it against the pelvis, including pelvic tilt. Use the convention named by the gait source. [Joint ranges](HUMAN-JOINT-RANGES.md) · [Rig readings](RIG.md)

### Evidence words

| Word | Meaning |
|---|---|
| cited (C) | The author read the publication or the table with the result. |
| abstract (Ca) | The figure is reported in the publication’s abstract. |
| secondary (Cs) | A review, textbook or other secondary source quotes the result. |
| measured (M) | The figure comes from a named dataset or take. |
| derived (D) | The guide shows the arithmetic and its assumptions. |
| unsourced (U) | Find a source before using the figure. |

### Using the numbers in GraphCode

This map uses a rig whose controls follow the gait example. Check the signs on your character and adjust the rig ranges before authoring a pose that needs them. [Walk and run](WALK-AND-RUN.md) · [Body size and balance](HUMAN-BODY-SIZE-AND-BALANCE.md)

| Anatomical angle | Rig control | Note |
|---|---|---|
| hip flexion | `thigh` fold | + swings the thigh forward |
| hip adduction | `thigh` side, negated | the rig's + side is outward (abduction +) |
| hip rotation | `thigh` twist | needs `twists=` in the rig; check the sign |
| knee flexion | `calf` fold | |
| ankle dorsiflexion | `foot` fold | pointing the toes (plantarflexion) is negative |
| toe (first MTP) extension | `ball` fold | stance data only in most sets |
| lumbar extension | `spine_01..03` fold, negated, shared between them | the rig's spine folds forward (trunk flexion +) |
| pelvis rise | `shift(Root, axis=<up>)` | centimetres |
| shoulder flexion | `upperarm` fold, after lowering the arm | |
| shoulder adduction | `upperarm` side = 90 + adduction | on a T-pose rig, side 90 brings the arm down |
| elbow flexion | `lowerarm` fold | |

## What your clip does, and what to read for it

| The clip | Read, in this order | Shipped example |
|---|---|---|
| smiles, blinks or opens a MetaHuman's jaw | [FACE-EXPRESSIONS.md](FACE-EXPRESSIONS.md), [CHARACTERS.md §9](CHARACTERS.md#9-flagship-recipe-metahuman-face-plus-gcmove-body-and-macro-motion): native face ownership | [FaceExpressions](../Examples/README.md#faceexpressions-smile-blink-and-jaw-opening) |
| closes a hand: a fist, a handle, a sword, a hammer, a tool | [HANDS.md](HANDS.md) Steps 3 and 5, **[The seat is never skipped](HANDS.md#the-seat-is-never-skipped)**, [Holding any weapon](HANDS.md#holding-any-weapon-the-order-and-what-to-do-when-the-hand-cannot-reach), [the `grab()` route for a rig without skin-hull bodies](HANDS.md#the-grab-route-named-pads-on-a-rig-without-skin-hull-bodies); [POSES.md](POSES.md); [HUMAN-GRASP-AND-REACH.md](HUMAN-GRASP-AND-REACH.md) | [SwordGrip](../Examples/SwordGrip/SwordGrip.gcmove) |
| holds a gun or other weapon, or uses one | [HUMAN-WEAPON-HANDLING.md](HUMAN-WEAPON-HANDLING.md), then the row above, then [HANDS.md Step 6](HANDS.md#step-6-hold-a-pistol-the-way-a-person-does) | [HandAndPistol](../Examples/README.md) |
| puts a hand on a place or an object, picks something up | [HUMAN-GRASP-AND-REACH.md](HUMAN-GRASP-AND-REACH.md), **Key poses carry the arm; IK lands the last few centimetres**, then **[The body joins a reach](HUMAN-GRASP-AND-REACH.md#the-body-joins-a-reach)** for a far place | [Standing reach](#a-standing-reach-with-the-body-joining) |
| carries, hands over, sets down or throws a prop | [Props that change holder](POSES.md#props-that-change-holder), then objects in [ANIMATION.md](ANIMATION.md) (`attach`, `detach`), [HUMAN-LIFT-CARRY-PUSH.md](HUMAN-LIFT-CARRY-PUSH.md) and [HUMAN-THROW-AND-STRIKE.md](HUMAN-THROW-AND-STRIKE.md) | |
| strikes, cuts, swings, kicks or punches | [HUMAN-THROW-AND-STRIKE.md](HUMAN-THROW-AND-STRIKE.md), [POSES.md](POSES.md#travel-between-two-built-poses), [NATURAL-MOVEMENT.md](NATURAL-MOVEMENT.md) for timing, and [MOVE-BALANCE.md](MOVE-BALANCE.md) | [Worked punch](#a-straight-punch-to-a-place-measured-at-contact) |
| stands, crouches, lunges or shifts weight on planted feet | [MOVE-BALANCE.md](MOVE-BALANCE.md), [HUMAN-BODY-SIZE-AND-BALANCE.md](HUMAN-BODY-SIZE-AND-BALANCE.md), [WALK-AND-RUN.md](WALK-AND-RUN.md) "draw the legs in place" | [Stand first](#stand-first) |
| walks or runs | [WALK-AND-RUN.md](WALK-AND-RUN.md), [HUMAN-WALKING.md](HUMAN-WALKING.md), [HUMAN-RUNNING.md](HUMAN-RUNNING.md) | [WalkAndRun](../Examples/README.md#walkandrun-a-rolling-walk-and-a-first-run) |
| walks on four legs, or moves one joint at a set speed | [WALK-AND-RUN.md](WALK-AND-RUN.md) for phased gait cycles and joint-speed timing, then [POSES.md](POSES.md#travel-between-two-built-poses) | [ElephantRig](../Examples/README.md#elephantrig-a-creature-from-a-mesh-with-no-bones) |
| climbs stairs or a ladder | [STAIRS.md](STAIRS.md), [HUMAN-STAIRS-AND-LADDERS.md](HUMAN-STAIRS-AND-LADDERS.md); in a game [STAIRS-IN-A-GAME.md](STAIRS-IN-A-GAME.md) | |
| jumps, lands, falls, or meets gravity and collision | [HUMAN-JUMP-AND-LAND.md](HUMAN-JUMP-AND-LAND.md), [MOVE-PHYSICS.md](MOVE-PHYSICS.md) | |
| turns, looks at something, moves the head | [HUMAN-TURNING.md](HUMAN-TURNING.md), [HUMAN-GAZE-AND-HEAD.md](HUMAN-GAZE-AND-HEAD.md) | |
| sits, stands up, gets down to the floor | [HUMAN-SIT-STAND-FLOOR.md](HUMAN-SIT-STAND-FLOOR.md) | |
| reaches, looks at or touches another character | Build each character in its own file. `Him = surface(part=…, along=File.Clip)` supplies the other character’s motion. `point(bone=$Him.head, at=(forward=9))` rides that character. `reach` and `aim` follow it. Contact can trigger their reaction in the build. | [Contacts and objects](ANIMATION.md) |
| opens a door, presses a button, works a device | [HUMAN-DOORS-AND-DEVICES.md](HUMAN-DOORS-AND-DEVICES.md), then the grasp row | |
| plays on a character with hair or clothes | [ANIMATION-HAIR-AND-CLOTH.md](ANIMATION-HAIR-AND-CLOTH.md), [GARMENT.md](GARMENT.md) | |
| is one layer of a game's runtime animation (Blend Spaces, Sync Groups, states, additive layers) | [ANIMATION-LAYERS.md](ANIMATION-LAYERS.md), [runtime composition](ANIMATION.md#build-the-runtime-performance-with-native-animation-tools), then [current terrain support](ANIMATION.md#slopes-and-stairs-current-support) | |
| needs a bone, a contact, a socket or a range the rig does not have | [GCRIG.md](GCRIG.md) first: change the rig, then come back | |

A clip that does several of these reads every row it touches. A sword combo, for example, is the hand
row (the grip), the strike row, the planted-feet row and the turning row.

## Before you call it done

Activity guides describe how to compose reusable poses and the existing controls/constraints. They do not
add `jump(height=)`, `vault()`, `pickup()` or `rise_from_floor()` keywords. Reuse or adapt the shipped examples
and verify the new body's ranges, contacts and timing; an activity name does not supply those decisions.

- Read the build's notes. A note naming a depth inside the skin, a joint at its limit, a residual or a
  refusal is part of the result; quote it, do not summarise it away. A full answer runs to tens of thousands
  of characters (every joint of every key, the drawn body, the collision setup). While you iterate, add
  `brief:true` to the `unreal_gc_apply` call: it returns each change's headline, every `WARNING`, a clip into
  the body, a line that ended short of where the file asked, each clip's `as built:` verdict and its length,
  with `notes_left_out` counting the rest. Call it once without `brief` when you need a joint's reading.
- Read the kinematics notes line by line: the peak speed, acceleration and **peak jerk**, the **slide while
  planted** line for each plant, and each plant's **let-go** line (the speed of the limb when its plant gives
  it up). A `WARNING` on any of them has a remedy in [VALIDATION.md](VALIDATION.md#read-these-notes-every-time):
  a let-go above 300 cm/s wants the plant's `weight=$Profile` eased out over more frames, and a slide above
  0.5 cm means the plant is not holding.
- Two more warnings that mean the clip is not what you meant: `barely moves` (no bone leaves its first pose
  by 0.5 cm or 1 degree, so it plays as a still; make the amounts bigger) and `held prop ... no finger
  tracks` (a hand holds a prop and no finger joint moves past 0.5 degrees; close the fingers with a `grab()`
  or a hand pose, [HANDS.md](HANDS.md)).
- A grip is judged by each finger's reported depth, then from the palm side, the back of the hand and
  from below ([HANDS.md](HANDS.md#the-seat-is-never-skipped)).
- Look at the whole motion, not one frame: several cameras, the beats, and a playback.
- **How to read the trails and the graph — what clean and jittery measure like, the there-and-back
  spike of a planted foot, the loop seam, and which build notes to read every time:**
  [VALIDATION.md](VALIDATION.md#judge-a-clip-on-its-trails-and-its-graph).
