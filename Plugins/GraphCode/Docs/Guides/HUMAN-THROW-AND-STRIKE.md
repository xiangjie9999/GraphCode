# Human movement: throwing and striking

[Human movement guides](GCMOVE.md#what-your-clip-does-and-what-to-read-for-it) · this page: how a person throws overarm and how a person punches.

This guide gives the numbers to check an overarm throw and a punch against: which part moves first, when each part peaks,
and the joint angles and speeds measured. The data are for the overarm baseball pitch and for punches; there is no source
for other throws (underhand, sidearm, javelin, football) or for kicks.

GraphCode has no throw or strike verb. [ANIMATION.md](ANIMATION.md) owns staging a movement; below is how to build one from
the verbs that exist, and where the tools stop.

**Reading the numbers.** Each row names its population and what was read (full text, table, results, abstract). *Cited* means
the number was on the page read; *derived* is arithmetic on cited rows. In pitch rows "foot contact" is stride-foot contact and
"release" is ball release. Most pitchers are male, adolescent to professional. Angle conventions differ between papers; where
a row states one, it is given. Copy a whole consistent set from one row; never mix studies into one pose.

## Quick start

**What it makes:** a straight punch (or kick, or a cut with a held blade) built from the fight library's poses and timed so
the fist is fastest at the contact. Use it for any strike; the numbers below are what to check the result against.

**Write it big.** A strike is authored with a large wind-up and a large follow-through unless the person asks for a small
one: the words, the dramatic and simple versions of one punch, and the table of what to dial for "simple", "heavier" or
"anime" are in [GCMOVE.md](GCMOVE.md#make-it-read-dramatic-by-default). On the library cross the dials are
`drive=`, `through=`, `snap=`, `speed=`, `home=` and `all.Cross.wind=`.

Save as `Content/Animations/Examples/FightCross.gcmove` (the shipped `Fight_20261124/FightCross.gcmove`):

```gcmove
gcmove 1 character:/Game/GraphCodeExamples/MetaHumanStrike_20261025/BP_StrikeStage part:Body worn:SkeletalMesh
         ik_rig:/Game/GraphCodeExamples/Fight_20261124/IKR_FighterBody
         controls:/Game/GraphCodeExamples/Fight_20261124/FighterBody
         physics_asset:/Game/GraphCodeExamples/MetaHumanBody_20261009/PHAT_ClothedReferenceBody
         presets:(/GraphCodeMove/Presets/Human/HumanBody,/Game/GraphCodeExamples/Fight_20261124/HumanFight)
         into:/Game/Animations/Examples fps:120
build {
  A_FightCross = $Strike(poses=$Keys, hit=$Hit, point=$RearFist)
}
Ready = pose(from=reference) { $Guard() }
Hit = pose(from=reference) { $Cross() }
Keys = pose(steps) { $Ready, $Hit, $Ready }
```

`$Strike` has two forms: `poses=` plays keys you list (above); `of=$Cross` plays the library's own moments (see "The library cross").

1. **Build:** `gc_apply create:true` (`dry_run:true` first; read every note and WARNING).
2. **See it:** `gc_render` the fist's trail from above, the side and the front, with its speed graph, then the frames.
3. **Change one thing:** `drive=`, `snap=`, `through=` or `distance=` on the `$Cross(...)` call, or `speed=` on `$Strike`.

| It looks wrong | Change this |
|---|---|
| The punch stops before the target | Add a Through pose and `carry=`, or declare the target from the stance |
| The fist is not fastest at contact | Move a pose; do not lower the effort |
| Locked legs, arm-only punch | Raise `drive=`, bend the knees in the pose (see mistakes below) |
| The cut's elbow folds near full reach | Write the reach bubble's max line as the place (see the table below) |

## What a correct-looking result is

- **A straight punch: a jab or a cross meets its target just short of full extension and finishes straightening THROUGH it; a light tap stops on the target.** Declare the target from the stance (see [GCMOVE.md](GCMOVE.md), the worked punch), not as a typed distance. A hook (about 117 degrees at the elbow) and an uppercut (about 100) land bent (Dinu and Louis 2020, elite boxers; 180 = straight). These are figures to check the built pose against, not to type: the author says the range (how far in front of the chest the knuckles land), and the elbow's angle is calculated from it and read back with a `note(...)` ([MOVE-AUTHORING-LOOP.md](MOVE-AUTHORING-LOOP.md#what-it-looks-like-in-a-file)). A sword swing extends the sword arm through the cut, and a kick's knee is straight at contact. Place the target where the extended limb ends, never the limb where a target happens to be (see "How to author it" below).
- **The body throws, not just the arm.** The pelvis turns first and further than the torso. Each segment starts as the
  one nearer the body reaches top speed.
- **At foot contact the hips and shoulders are turned apart.** That gap is about 50-57° in the high-school, college and
  Division I pitchers measured, and 22-31° in the adolescents of another study. By release it has closed to about 12°.
- **The arm is cocked far back, then whips forward in about 50 ms.**
- **The trunk leans forward at release.**
- **A punch uses the legs.** More knee bend at impact and more leg force went with more punch force.
- **The order is not a perfect chain.** None of 208 pitches was fully proximal-to-distal; do not animate a textbook
  sequence where every peak follows the last.

## The movement, in order

### An overarm pitch

Foot contact is 0% and release is 100%. Times as a share of that interval are from Seroyer 2010 (a review table)
unless a row says otherwise. Foot contact to ball release is **0.145 s** (Seroyer 2010).

| Event | When (% of foot contact to release) | Source |
|---|---|---|
| Stride-foot contact | 0% | |
| Pelvis peak speed | **25-39%** (Seroyer 2010). **12 ± 11%**, 596°/s (Orishimo 2023) | cited (secondary, Table 1), Seroyer. cited (abstract), Orishimo |
| Upper-trunk peak speed | **51-52%** (Seroyer). **36 ± 11%**, 959°/s (Orishimo) | same |
| End of late cocking | before the arm's peak external rotation | cited (secondary, text), Seroyer |
| Peak external rotation | **81%** | cited (secondary, Table 1), Seroyer |
| Elbow-extension peak | **90-95%** | same |
| Forward-trunk-tilt peak | 93-96% | same |
| Ball release | 100% | |
| Shoulder internal-rotation peak | **102-104%** (3-4 ms after release) | same |

- The arm goes from about 175° of external rotation to about 100° of internal rotation in **42-58 ms** (Seroyer 2010, text).
- *Derived* gap from Orishimo, assuming Seroyer's 0.145 s interval: (36 - 12)% x 0.145 s is about **35 ms** between pelvis and
  trunk peaks (a calculation, not a reported value).
- Order of peak angular velocity, 208 pitches by 22 pitchers: **none** was fully proximal-to-distal; 14 different orders were
  seen, the most common **pelvis, trunk, arm, hand, forearm** (Scarborough et al. 2020, abstract).
- Professionals rotate the trunk **later** in the pitch (Aguinaldo et al. 2007, 38 pitchers, abstract; no numbers). 16 of 17
  position and timing parameters were the same across youth, high school, college and pro (Fleisig et al. 1999, abstract).

### Striking in general

| Value | Population | Source |
|---|---|---|
| Striking and throwing are generally ordered from the body outward. The moving upper segment makes the lower one lag, then whips it forward (shown for thigh and shank in kicking and upper arm and forearm in pitching) | Review | cited (abstract), Putnam 1993 |
| Golf: pelvis, upper torso, hand, with **rising peak speed** at each step, in all shots, levels and sexes | 45 golfers | cited (abstract), Tinmark et al. 2010 |

### A punch

| Value | Population | Source |
|---|---|---|
| Karate straight punch (choku-zuki): the whole movement and muscle activity happen **within 400 ms** | 18 karatekas + 19 novices | cited (abstract), Vences Brito et al. 2011 |
| Reverse punch (gyaku-tsuki): whole execution **about 0.3 s**. Muscle onsets from **-0.31 s** (front-leg quadriceps first) to -0.11 s | **1** elite male | cited (results, discussion; only one subject), Csákvári et al. 2025 |
| Boxing: average speed at contact **5.9-8.2 m/s**. Peak speed **6.6-12.5 m/s**, reached **8-21 ms before contact** | 4 experienced boxers | cited (abstract), Whiting et al. 1988 |
| Single maximal punch contact speed **9.26 ± 2.09 m/s**. Hooks are faster than jab or cross. Jab and cross take less time to land than hooks | 10 competitive boxers | cited (abstract), Piorkowski, Lees & Barton 2011 |
| Lead straight punch "overall time" **45.0 ± 5.1 ms**. Peak fist speed 7.16 m/s | 16 male boxers | cited (results), Liu et al. 2022. The 45.0 ms is **undefined**: probably time on the force target, **not** the full arm movement. **Do not use it as punch duration** |

## Angles and distances

### Joint angles in a pitch

| Value | Population and convention | Source |
|---|---|---|
| Stride length **84.1 ± 4.8% of body height**. At stride-foot contact: lead knee **134.0 ± 9.2°** (about 46° flexion), shoulder abduction **85.2 ± 13.3°**, external rotation 75.7 ± 21.3°, elbow flexion **101.3 ± 17.3°** | 107 high-school pitchers, 16.3 y. Knee: 180° = straight. Elbow: 0° = straight | cited (Table 1; methods), Tanaka et al. 2020, *OJSM* |
| Markerless, in-game. At foot contact: lead knee **52.2 ± 6.7°**, shoulder abduction 83.0 ± 12.8°, elbow 102.5 ± 16.6°, **hip-shoulder separation 57.3 ± 9.8°**. **Peak external rotation 179.1 ± 9.8°**. At release: hip-shoulder separation 12.2 ± 9.4°, trunk flexion -36.8 ± 7.2° (forward), abduction 92.6 ± 7.7° | 51 NCAA D-I pitchers, 509 fastballs. Footnotes to Table 1 give the conventions (the knee convention is not stated in the research) | cited (results tables), Giordano et al. 2024, *OJSM* |
| **Hip-shoulder separation 50 ± 12°** at foot contact. Peak pelvis speed 596°/s at **12 ± 11%** of the interval. Peak trunk speed 959°/s at **36 ± 11%** | 29 male pitchers, 17 ± 2 y (23 high school, 6 college) | cited (abstract), Orishimo et al. 2023, *JSCR* |
| Hip-shoulder separation at foot contact **21.9° / 31.1° / 30.0°** (low / moderate / high sport specialization) | Adolescents. Degrees | cited (abstract, in a result list), Johnson et al. 2026, *Sports Health* |
| End of late cocking: **elbow 95°, external rotation 165-175°, abduction 90-95°**, horizontal adduction 10-20° | Review of pitching data | cited (secondary, text), Seroyer et al. 2010, *Sports Health* |
| At release: **elbow 25°, abduction 93°**. Pelvis peak **400-700°/s**. Forward trunk tilt **32-55°** | same | cited (secondary, text), Seroyer 2010 |

**Where the sources disagree.** Pelvis and trunk peak timing: Seroyer's review 25-39% and 51-52% of the interval, Orishimo
12 ± 11% and 36 ± 11% (both: pelvis first). Peak shoulder external rotation: 165-175° (Seroyer) against 179 ± 10° (Giordano).
Hip-shoulder separation at foot contact: 50 ± 12° (Orishimo), 57 ± 10° (Giordano, D-I), 22-31° (Johnson, adolescents). Lead
knee at foot contact: 134.0° with 180° straight (Tanaka, about 46° flexion) against 52.2° (Giordano, convention not stated;
close if flexion). The hand often peaks before the forearm.

### A punch's body

| Value | Population | Source |
|---|---|---|
| More punch force goes with more knee flexion at impact and more leg force. Knee angle at impact **0.81 / 0.91 rad** (about 46° / 52°). Elbow at impact **1.19 rad** (about 68°) -- **the elbow figure is NOT a pose to author** (the karate junzuki is a straight punch; the paper's angle convention is not stated in the abstract read) | 9 karatekas, junzuki punch | cited (abstract; rad to ° is the research's own conversion), Rinaldi et al. 2018 |

## The most common mistakes

1. **A throw made by the arm alone**, or **everything peaking together** (pelvis, trunk and arm peaks are separated in time:
   about 35 ms between pelvis and trunk by one derivation).
2. **A perfectly sequential textbook chain.** No pitch of 208 was fully proximal-to-distal.
3. **Hips and shoulders facing the same way at foot contact** (about 50-57° apart in the pitchers measured, closing to about 12°).
4. **A slow cock-to-release** (42-58 ms).
5. **A straight punch that has already stopped at contact.** A jab or cross meets the mark with a little bend, then extends through it. A hook or uppercut keeps its bent-arm shape. For a cut or kick that should reach full extension, read the reach bubble's maximum and check the actual joint angle. MetaHuman's fold zero is the bind pose, about 37 degrees bent at the elbow.
6. **A punch with locked legs, or one that runs long.** More knee flexion at impact went with more punch force. A karate
   straight punch is done within 400 ms, a reverse punch in about 0.3 s. Do not take 45 ms as a punch's duration.

## How to author it in GraphCode

GraphCode has no throw, punch or release verb. These parts exist.

### The library cross

With HumanFight in the file's `presets:` header, write this inside `build { }`:

```gcmove
A_Cross = $Strike(of=$Cross, point=$RearFist, guard=2)
```

The preset draws the guard, load, start, bent contact, follow-through and home. Adjust `drive=`, `snap=`,
`through=` and `distance=` on that call. For a named stage target, add `to=$Bag`. For keys you draw,
[read the contact shape and foot height](GCMOVE.md#read-your-own-measurements) and use distinct
[pose names](GCMOVE.md#names-already-used-by-the-human-presets).

### A jab from four drawn poses

With HumanFight in `presets:`, write ready, contact, through and return in one ordered list.
The contact places the lead knuckles at the mark. The through pose takes them beyond that mark,
so the point can keep moving through contact before coming back to the guard.

```gcmove
build {
  A_Jab = $Strike(poses=$JabKeys, hit=$JabContact, carry=$JabThrough, point=$LeadFist, guard=1)
}
JabKeys = pose(steps) { $JabReady, $JabContact, $JabThrough, $JabReady }
```

A four-pose jab
draws the contact with `$Jab()` and the through pose with `$Jab(through=1)`. For a fixed stage mark,
put `reach(arm_l_limb, from=$LeadFist, to=$JabTarget) [key]` in the left-hand contact pose.
Read the leading-frame fist speed against its peak and check the elbow at contact.

A positive HumanBody `$Back(twist=...)` turns the chest right relative to the pelvis.
With HumanFight's default left-lead `$Torso`, decrease `twist=` when the chest faces right of a
straight-ahead target and needs to turn left. With `southpaw=1`, the same decrease is mirrored
and turns the chest right. Use the [heading reading](GCMOVE.md#read-your-own-measurements)
to check the actual shoulder turn after the solve.

To lift the lead shoulder toward the chin while a reach places the hand, draw the clavicle on
its own. On the MetaHuman rig, `$UpperArm(raise=none, azimuth=none, shrug=0.30, shoulder_forward=0.40, right=false)`
turns only the left clavicle. This leaves the upper-arm and forearm path to
`reach(arm_l_limb, from=$LeadFist, to=$JabTarget) [key]`. For a right lead, use `left=false`
and the right arm chain and fist point. Read the `upperarm_l` or `upperarm_r` joint's height and
forward position from the solved key.

### An authored front kick

With HumanFight in the `presets:` header, define a ready pose, chamber and contact, then put the
`$Kick` call in `build { }`.

```gcmove
build {
  A_FrontKick = $Kick(poses=$KickKeys, load=$Chamber, hit=$KickContact, point=$RearBall, pivot=0)
}
KickKeys = pose(steps) { $Ready, $Chamber, $KickContact, $Ready }
```

`load=` and `hit=` name poses in the list. `point=` names a point carried by the kicking foot, such
as the library's `$RearBall` on the right foot. For an exact contact, place that point with a
`reach(leg_r_limb, from=$RearBall, to=$Target) [key]` in `$KickContact`. With the right foot kicking,
`pivot=0` keeps the supporting left foot flat.

The four-entry call travels straight from contact to the return pose. To show the kick folding
back through chamber, draw a distinct `$Rechamber` pose, insert it between `$KickContact` and
the final `$Ready`, and add `carry=$Rechamber` to the call. The clock comes to rest at the named
carry pose. Compare the leading-frame foot speed with
the clip's peak and read back the supporting plant and contact reach.

| You want | Use | Notes |
|---|---|---|
| A staged action with anticipation and follow-through | The stages in [ANIMATION.md](ANIMATION.md#compose-movement-in-stages): "a sword swing normally involves the shoulder and torso as well as the hand" | Contact IK does not invent these choices |
| Segments that peak one after another | `swing` on each segment's bones with its own `profile`, the peaks placed in the order and at the times above | Pick one study's set. Place the peaks on the clip's clock |
| An arm that trails the trunk | `swing(arm_R, axis=fold, by=$Arc, follow=auto)`. `follow=0.2` chooses 20% | ANIMATION.md calls it "a procedural heuristic, not a balance/muscle simulation or universal human preset". It does not know the pitch's order. Check the order of peaks against the table |
| Exact moments | `at(frame=..., arrive=...)` controls on an instruction | ANIMATION.md: "Frame numbers refer to the original clip" |
| The legs and stride | `plant(leg, on=$Floor, contact=Sole, ...)` with `swing` on `thigh`, `calf`, `foot` | [ANIMATION.md](ANIMATION.md#compose-movement-in-stages) and [WALK-AND-RUN.md](WALK-AND-RUN.md) for the joint mapping. A stride of 84% of body height is a distance to check in a render, not a verb |
| Flat lead foot and rolling rear foot in a cross animation | Use `plant(leg_l, on=$Floor)` for the flat left lead foot (no `roll=`: the heel stays down). Draw the rear heel lift with `heel_r=` on the human `Stance()` preset. In the traveling clip, use `plant(leg_r, on=$Floor, roll=(Heel_R, Ball_R, Toe_R))` on PoseBody so the rear heel can rise. | Use the chain and back-to-front contacts declared by your rig. Check the held-point error in the build notes and inspect the heel, ball and toe trails from the side and overhead. [Rolling feet](MOVE-BALANCE.md#balance-while-moving-runs-run-ups-and-stops) |
| A drawn hook whose lead foot turns around its ball | Two keys of one stance: the guard `$Stance(turnout_l=0, stance_turnout_l=0)` and the turn `$Stance(turnout_l=-30, stance_turnout_l=0, heel_l=18)`. The 0 is this example's opening turnout: write the turnout the foot first stands at, keep it in `stance_turnout_l` and keep `forward_l` and `out_l` the same while the foot stays on its mark, and draw the turn with `turnout_l`; the knees, hips and weight change as the move needs. In the clip, `plant(leg_l, on=$Floor, roll=(Heel_L, Ball_L), pivot=(on=Ball_L))`, the other foot planted. The roll holds the lowest listed point and the pivot lets the heading turn while the ball is that point: draw the heel high enough for the ball to become the held point, keep that knee soft, and check the held point and the heading in the build. | [Carried arm and target](GCMOVE.md#a-carried-point-aimed-at-a-fixed-mark) |
| Set a timed clip's duration and hold a pose | Put `seconds=1.5, to=$Done` on its timed pose list where `Done` labels its final step. Add `stops=($AtCounter=0.4)` for a 0.4 s hold. The effort clock gives the stored duration. | [Read the timing](MOVE-PARAMETRIC-POSES.md#a-time-to-a-named-pose) |
| Elbow, shoulder, trunk | `lowerarm` fold for elbow flexion. `upperarm` side = 90 + adduction on a T-pose rig, so an abduction near 90° is near `side` = 0. Spine fold for trunk flexion | [WALK-AND-RUN.md](WALK-AND-RUN.md#2-draw-the-legs-in-place). Check every sign with a one-pose render |
| A closed fist on a punch | [HANDS.md Step 3](HANDS.md#step-3-make-a-fist) | |
| A hand that arrives and stays on a target | `reach(arm_r_limb, contact=..., to=$Point, weight=$profile)`. For a strike that meets a mark and goes on, put the reach in the contact pose with `[key]` instead ([pinning a strike to its mark](MOVE-AUTHORING-LOOP.md)). Targets can be attached to a body bone with `point(bone=..., at=(...))` | A punch's impact force, a hit reaction and a bag's response are not authored by any verb in the guides |
| A chin or jaw to aim at | Measure the chin from the head joint in front and side views. A head-attached point or a socket named `chin` follows the head. To fix the chin at the guard, express the offsets in the character's directions at that pose and write `GuardChin = point(bone=head, at=(forward=…, down=…), in=$Guard)` with your distances in centimetres. `Jaw = point(bone=pelvis, at=(forward=95), in=$Guard, level=$GuardChin)` puts the mark 95 cm ahead of the guard pelvis at `GuardChin`'s height. A note on the built clip can check the distance and height. | Use the measured chin of the character. `level=` takes the height from a fixed point in the same clip. |
| **A sword cut or kick at full extension** (for a jab or cross, declare the target from the stance as in "What a correct-looking result is") | **Three steps.** (1) Shift the weight with `balance(pelvis, over=(...), at=$Front)`, the place it goes (a cross: forward and over the lead foot; a kick: `over=(leg_l_limb)`, at the middle of the standing foot, and no `bones=`, which lets balance fold the trunk over the foot instead of moving the body). (2) Draw the reach bubble on the key's source pose with `key:` naming the key, ask toward the target with no `distance`: its MAX EXTENSION is the straight limb from the body balance leaves with the limb out (the answer's build says where the limb's own weight leaves the hips, and the line is searched again from there: a kick's leg carries them 7 cm less far than the weight shift alone) ([HUMAN-GRASP-AND-REACH.md](HUMAN-GRASP-AND-REACH.md), the call in step 2 of "A cut with a held blade" below). (3) Write its max line as the place, `reach(limb_r, to=$Max)` with no `from=` (the line is the chain's end), and stand the target (the bag's front) there. Save the numbers the bubble gave (direction, distance, line) beside the key. | A `reach` to a point the arm can reach with room to spare is NOT full extension: the limb solve folds the elbow to land on it. Near full length a limb gives centimetres for tens of degrees of elbow (the cross: 1 cm inside its 59 cm arm = 21 degrees), so copy the max line as answered, never rounded inward. Do NOT hold the elbow straight with `at(bone=lowerarm_r, axis=fold, angle=0)`: an angle counts from the mesh's bind pose, and on a MetaHuman elbow that is about 37 degrees bent (`[readings]`: fold range -41.3 to 113.4). Read the impact frame's elbow (knee) before calling it a punch (kick). To make the fist or blade fastest at that pose, time the travel with `[point=$Tip, strike=$Contact]` ([POSES.md](POSES.md#a-strike-name-the-point-and-the-pose-it-lands-on)) |
| A ball held, then thrown | The ball is a prop attached at the hand's socket ([HANDS.md](HANDS.md)). Its release is a native attachment event | ANIMATION.md: "The grab bake does not perform those runtime attachment events". Its flight is the game's, not `.gcmove` |

**Frame rate.** The important events are tens of milliseconds long. At `fps:60`, 0.145 s is about 9 frames and 42-58 ms
is about 2.5-3.5 frames (*derived*: frames = seconds x fps). At `fps:30` it is half that. The body-collision audit is
"not continuous collision detection", so check very fast motion at an appropriate fps
([ANIMATION.md](ANIMATION.md#body-collision-coverage)). A pitch has a very large external rotation (about 165-179°)
that a rig built for standing may not allow; widen the range in the rig as WALK-AND-RUN.md does for a gait, and read
the `WARNING joint limit` lines. The upper arm's turn about its own length is `axis=twist`. On the MetaHuman template,
**twist + turns the upper arm IN** (the forearm comes forward), and an arm cocked back over the
shoulder already reads at its outward stop (-73.8): the cock is the lay-back, and the strike is the turn in.

**Hips against shoulders.** WALK-AND-RUN.md's run example rig does not map pelvis turn or trunk twist; the MetaHuman
template ([Examples/MetaHumanBody.gcrig](Examples/MetaHumanBody.gcrig)) does: `pelvis` fold, side and twist (twist +
turns the body to its RIGHT, measured from native positions) and trunk twist on `spine_04`/`spine_05`. A right-handed
strike loads to the right (twist +) and drives to the left (twist -); turning the wrong way pulls the striking shoulder
back and the hand never comes across the body . Hip-shoulder separation is the pelvis turned
further than the trunk. `balance()` ([MOVE-BALANCE.md](MOVE-BALANCE.md)) keeps the mass over the planted feet; it is
static, so the push of a strike is still yours.

### A cut with a held blade

**Declare the places, do not tune them.** Where the hand, the blade and its cutting part belong is written as places and
reached to, and the build reads each back as met or missed: [MOVE-AUTHORING-LOOP.md](MOVE-AUTHORING-LOOP.md#four-rules-for-every-motion).
### A held blade in a key pose: declare the grip, the blade and its edge

A key says where the body is, where the sword hand is from its shoulder, and where the blade points. The build works out the elbow, the forearm's turn and the edge; nothing is a joint number. The worked example is `Content/Animations/DiagCut/DiagCut_Keys.gcmove`: a falling diagonal cut in four keys (guard, wind-up, hit, end). Each key is one sentence at the top of the file, then two lines. Copy its head: the marks, the grip, the body pose `$CutBody` and the read-back pose `$Facts`.

1. **One grip for every pose.** Only `let_go` changes between poses: how far the wrist is let go toward the blade (range -16.8 to 38.5). The seat, fist and thumb are pasted from `Examples/SwordGrip/SwordGrip.gcmove` ([HOLDING-A-SWORD.md](HOLDING-A-SWORD.md)):

   ```gcmove
   SwordArm = pose(let_go=2.0) { $Hand(wrist=-30, wrist_side=$let_go, left=false) $SwordSeat $SwordFist $SwordThumb }
   ArmF = bones(upperarm_r, lowerarm_r)
   Blade = frame(bone=blade_r, toward=+X, up=+Z)
   ```

   `ArmF` leaves out `hand_r`, so the wrist stays as the grip set it. The grip keeps the blade at least 38 degrees off the forearm (72 at `let_go=2`, 49 at 25, 38 at 36).
2. **A pose in the air (guard, coil, wind-up, follow-through): the hand's place, then the blade's direction.** The body turns round before the sword does, so a cut's wind-up is two poses. At the coil the hips are fully turned and the sword is only rising. At the wind-up the blade is furthest back and the hips have already started round while the chest waits. With one wind-up pose every part stops dead together at the top.

   *Coil: the hips turn away first, 45 right, the weight over the rear leg; the hand only on its way up, beside the right shoulder, the blade standing up and tipping back.*
   *Wind-up: the blade is furthest back, the hips already started round (30 right) with the chest wound 30 behind them; the hand high, outside the right shoulder; the blade points back and to the right, 30 up.*

   ```gcmove
   KCoil = clip(frames=1) {
     $CutBody(hips=45, lag=15, side=1, sink=14, front=-0.5, lean=2)
     $SwordArm(let_go=30)
     reach(sword3_r, to=point(bone=upperarm_r, at=(up=12%, right=32%, forward=15%), of=sword3_r, facing=character), give=any)
     aim($ArmF, from=$Blade, toward=(up, back=25, right=15), relative=character)
     reach(arm3_l, to=point(at=(left=14, forward=44, up=120)))
     $FreeHand
     $Facts
   }

   KWind = clip(frames=1) {
     $CutBody(hips=30, lag=30, side=1, sink=18, front=-0.45, lean=0)
     $SwordArm(let_go=25)
     reach(sword3_r, to=point(bone=upperarm_r, at=(up=32%, back=10%, right=28%), of=sword3_r, facing=character), give=any)
     aim($ArmF, from=$Blade, toward=(back, right=20, up=30), relative=character)
     reach(arm3_l, to=point(at=(left=12, forward=48, up=122)))
     $FreeHand
     $Facts
   }
   ```

   The `reach` puts the HAND where it says, from the shoulder, in shares of the arm's length laid straight. The shares taken together are how far out the arm is (the coil's 12, 32 and 15 make 37%; 100% is straight). `facing=character` makes the place ride the posed shoulder. In every `point(at=(...))`, `left`, `right`, `forward` and `up` are the character's own: a place on the character's left is `left=`, never `right=`. Write no `from=` on this reach: with a `from=` on the blade the shares stop meaning the arm's extension. The `aim` says where the blade points.
3. **The contact: the cutting part ON the mark, then the blade's direction, which may give.**

   *Hit: the cut lands, hips 20 left and the chest 10 past them so the sword shoulder comes through; weight forward, the trunk leaning 18, the knees giving. The cutting part of the blade is on the mark; the blade still points a little up and to the side it came from.*

   ```gcmove
   Cutting = point(bone=blade_r, at=(60, 0, 0))
   Neck = point(at=(forward=142, right=12, up=140))

   KHit = clip(frames=1) {
     $CutBody(hips=-20, lag=-10, side=1, sink=45, front=0.5, lean=18)
     $SwordArm(let_go=36)
     reach(sword3_r, from=$Cutting, to=$Neck)
     aim($ArmF, from=$Blade, toward=(forward, up=20, right=10), relative=character, give=any)
     reach(arm3_l, to=point(bone=spine_05, at=(left=24, forward=26, down=10), relative=spine_05))
     $FreeHand
     $Facts
   }
   ```

   `give=any` on the line that may give removes the "cannot both stand" warning; the build then says how far that line gave ("Line N gave 2.9 cm"). The elbow is not typed.
4. **How long the arm is at a contact follows from how far the mark is.** The build's FACT line for the reach gives the arm as a percent of its laid-straight length and the elbow's inside angle. The contact above, the mark at 142 cm forward, gives 87% and an elbow of 122 degrees. Use this form when the pose's body is already where you want it. When the FACT line says the arm is over about 95% (a low or far mark reads stiff), or you want the arm at a length of your choosing, declare the arm and let the body bring the blade:

   ```gcmove
     reach(sword3_r, to=point(bone=upperarm_r, at=(forward=84%, down=12%, left=18%), of=sword3_r, facing=character), give=any)
     aim($ArmF, from=$Blade, toward=(forward, up=20, right=10), relative=character)
     shift(pelvis, from=$Cutting, to=$Neck, frame=character, rise=1)
   ```

   The hand's shares are the arm's length (here 87%; 90% out and a 128 degree elbow as built). The `shift` goes after the sword arm's `reach` and `aim` and before the free hand's `reach`. The build reports it: "`'pelvis' moved 5.86 cm (-3.32, -2.03, 4.38) ... of 5.86 asked`", the two numbers equal when the body brought the blade. Without `rise=1` the pelvis moves along the ground only, and the build says how far the mark is above where the body brings the blade ("$Neck is 4.4 cm ABOVE ... lift the reaching chain, or write rise=1 to let the body rise"). Do not type the elbow.
5. **Always write `relative=` on an aim.** `relative=character` for a direction in the room (a blade at a target); `relative=level(spine_05)` for a direction as the chest faces it ("straight back", "out to the right").
6. **The body's place comes from the body pose's own words** (`hips=`, `lag=`, `sink=`, `front=`, `lean=`), not from the sword arm. **The free arm** is a reach to a declared point. Hang it off `spine_05`, written in the room's axes: `point(bone=spine_05, at=(left=14, forward=32, down=8), facing=character)`. A place in the room (`point(at=(left=..., forward=..., up=...))`) stays put while the chest turns away from it and ends out of reach (10 cm short at a 55 degree turn); the `spine_05` place goes with the body and keeps its side. `relative=spine_05` instead makes it ride the chest's own turn: right for a hand held in front of the chest, wrong for a hand at the hip while the chest turns 55 degrees (it is carried behind the body). Keep the hand a few cm clear of the ribs: a forearm laid against them makes the collision stage slide it and the arm stutters. Where the reach leaves the upper arm's roll on a stop ("a key near a stop"), aim its two bones instead: `aim(upperarm_l, ...)` and `aim(lowerarm_l, ...)`. **`$Facts`** is a pose of `note(...)` lines (blade heading, blade to forearm, cutting part to the mark, elbow inside angle); it reads each declaration back and is never the way a pose is found.

**A cut from the other side** (a backhand) is `$CutBody(..., side=-1)`. `side` is the side the cut comes from (1 the sword side, -1 across), and the chest stands at `hips + side * lag`, so with `side=-1` the chest winds the other way. The author flips the signs of the hips (a coil of `hips=-40`, a contact of `hips=10`), puts the sword hand's shares on the left (`left=40%`), and puts the mark on the left. The feet marks and the left foot forward stay.

**What is fixed and what gives.** With the grip holding the wrist the arm has 5 freedoms: shoulder 3, elbow 1, forearm turn 1.

| Line | Takes |
|---|---|
| a place for the hand or the cutting part | 3 |
| a blade direction | 2 |
| an elbow direction (`aim(upperarm_r, ...)`) | 2 |

A place and a blade direction already use all five, so a third typed direction must give way. That is why a cut pose does not type the elbow.

- The blade stays at least 38 degrees off the arm's line, so a blade direction the arm cannot hold at that hand place makes the HAND give. A hand that gave more than about 10 cm means change the BLADE's direction, not the hand's place. Directions that built:
  - hand high outside the sword shoulder: blade back and up, `(back, right=20, up=30)`;
  - hand over the opposite shoulder, arm across the chest: blade standing up, `(up, back=45, left=5)` (the hand gave nothing);
  - hand low beside or behind the sword hip: blade back and a little UP, `(back, right=20, up=15)` (the hand gave 5 cm). Pointing it down there, `(down, back=30, right=20)`, gave 30 cm.
- A forehand cut lands palm up, at the forearm's turn stop (`lowerarm_r` turns -90.6 to 90.6; thumb-up is 0). That is anatomy: a reading near the stop is expected there.
- A place the arm cannot reach is a WARNING ("ends N cm short of its place"; "the chain spans at most N cm laid straight"). Move the mark nearer or the body forward.
- Type the upper arm's direction only for a deliberately folded arm, such as a close guard: `aim(upperarm_r, toward=(down, forward=20, right=10), relative=level(spine_05))`, then the blade aim. It is the elbow's line; the blade aim then gives or holds as in the table.

**Do not write these for a held blade:**

- `reach(sword3_r, from=$Blade, to=frame(..., toward=..., up=...))` for a wind-up or follow-through. It lands on the frame by making up the facing with the wrist (forearm twist -90.6, wrist fold +43, wrist side -61, all on stops). A 0.00 cm miss with joints on stops is a bad pose.
- `aim($ArmR, ...)` where the group includes `hand_r`: it resets the wrist to neutral and drops the grip's let-go.
- Typing a forearm twist (`swing(lowerarm_r, axis=twist, by=...)`) or wrist signs: the grip's `let_go` and the declared blade set them.

One thing cannot be declared yet: keeping the blade on the cut's plane BETWEEN two poses whose sword arm turns more than about 120 degrees. Until a path word does it, add a passed key in the middle of that stretch.

**The feet.** The front foot stands flat: a plain `plant(leg_l, on=$Floor)`. A foot that turns on its ball with its heel lifting (the rear foot of a cut, as `$CutBody` draws it) is planted rolling on heel and ball: `plant(stand_r, on=$Floor, roll=(Heel_R, Ball_R))`. A plain plant flattens that foot against its drawn heel and the leg above it pops. Adding the toe (`roll=(Heel_R, Ball_R, Toe_R)`) makes it turn on its toe tip and the ball slides.

**THE MOTION: time the keys (a sword slash is hand-written `.gcmove`; no generated take).** When the keys build clean, a second file reads them and says only WHEN. This is the diagonal cut's motion file, beside its keys file (the paths in its header are for example: use your own character, rig and folder):

```gcmove
gcmove 1 character:/Game/GraphCodeExamples/BlueEdge_20261013/BP_BlueEdgeMetaHuman part:Body worn:SkeletalMesh
         ik_rig:/Game/GraphCodeExamples/BlueEdge_20261013/IKR_BlueEdgeMetaHuman
         controls:/Game/GraphCodeExamples/BlueEdge_20261013/MetaHumanSwordRig
         physics_asset:/Game/GraphCodeExamples/MetaHumanBody_20261009/PHAT_ClothedReferenceBody
         into:/Game/Animations/DiagCut fps:120
build {
  A_DiagCut = $DiagCut
}
Floor = ground(z=0.85)
Sword = surface(part=Sword)
Cutting = point(bone=blade_r, at=(60, 0, 0))
GuardK = pose(source=/Game/Animations/DiagCut/A_DiagCut_Guard, from=reference) { }
CoilK = pose(source=/Game/Animations/DiagCut/A_DiagCut_Coil, from=reference) { }
WindK = pose(source=/Game/Animations/DiagCut/A_DiagCut_Wind, from=reference) { }
HitK = pose(source=/Game/Animations/DiagCut/A_DiagCut_Hit, from=reference) { }
EndK = pose(source=/Game/Animations/DiagCut/A_DiagCut_End, from=reference) { }
OverK = pose(source=/Game/Animations/DiagCut/A_DiagCut_Over, from=reference) { }
HomeK = pose(source=/Game/Animations/DiagCut/A_DiagCut_Guard, from=reference) { }
Hips = bones(pelvis)
Chest = bones(spine_01, spine_02, spine_03, spine_04, spine_05)
Keys = pose(steps) { $GuardK, $CoilK, $WindK, $HitK, $EndK, $OverK, $HomeK }

DiagCut = clip(frames=204, coil=0.30, wind=0.15, in=0.22, out=0.26, back=0.52, home=0.25) {
  $Keys [seconds=($coil, $wind, $in, $out, $back, $home), point=$Cutting, fastest_at=$HitK, stops=($EndK), stagger=($Hips=0.25, $Chest=0.12, arm_l=0.15)]
  plant(leg_l, on=$Floor)
  plant(stand_r, on=$Floor, roll=(Heel_R, Ball_R))
  collision(self, $Sword)
}
```

- **It is a whole file: the same header as the keys file, without its `presets:` line** (a motion file calls no preset), the `build { }` block naming the one clip, then the definitions. `into:` is the keys' folder, and each `source=` is a key the keys file built there, so build the keys file first. If your motion file does name HumanBody in `presets:`, call the two groups something else (`CutHips`, `CutChest`): `Hips` and `Chest` are HumanBody's own poses, and the build refuses "your group Hips (line N) has the name of HumanBody's pose $Hips".
- **One length in seconds per stretch, as the clip's own values:** the coil, the wind-up, into the contact, the follow-through, the recovery past the guard, home. The coil is the slow one; the wind-up is short, because the hips have already started round; the way out of the contact is longer than the way in, because a blade stopped from its top speed needs about twice its way over that speed. For a faster cut, shorten the stretch into the contact.
- **`point=$Cutting, fastest_at=$HitK`**: the blade's cutting part is at its fastest on the contact key. The build reports for this file that the speed tops at the contact, 15.6 m/s at 0.670 s.
- **The first and last keys rest; every key between is PASSED unless `stops=` names it.** The coil, the wind-up and the contact are passed (the coil turns straight into the cut and the cut carries on past the contact). `stops=($EndK)`: the follow-through ends in a momentary rest and recovers from rest; without it the end reads as a hitch. Name in `stops=` only an in-between key where the whole body really rests: the last key is at rest already, and naming it is refused.
- **When the build says "with these seconds the speed cannot top at $HitK ... $EndK at about N s would allow it"**, shorten the stretch after the contact so the next key falls at the second it names, and set `frames=` to the new total seconds times fps. For a flat cut, `out=0.26` to `0.12` and `frames=187` made the speed top at the contact, 18.1 m/s.
- **`stagger=`** plays in the stretch into the contact: the hips lead, then the chest, then the arm; `arm_l=0.15` starts the free arm's pull-back early. Write no `into=` beside `fastest_at=`: the build refuses both ("a stagger plays in one stretch, and into= and strike= each name one").
- **Both feet planted, and `collision(self, $Sword)`.** Time only keys that build CLEAR. A key that starts inside the body or the handle makes the motion's collision fit refit every sample and keep the overlap anyway: a two-handed cut whose left fingers started 0.4 to 1.0 cm inside the handle took 1064 s to build and stalled in the wind-up, and the same keys with the collision line taken out built in 30 s. Fix the key, not the motion; to see the clock alone while a key is still being fixed, build once without the collision line.
- **Judge it by the film** a viewer sees: the floor, the dressed character, the whole body in frame. The blade travels one arc, its edge keeps facing the way it travels, the elbow is nearly straight early in the cut and only fully straight late, and it never twists on the way.

**THE SHORT FORM.** A cut is two keys, each solved alone as a one-frame clip, and a cut that travels the blade between them. Every line below is built. The `CockHand`, `SlashHand` and `reach(sword3_r, from=$Cutting, to=$Bar)` lines in it are places declared and reached to.

A cut is TWO files. A KEYS file, whose `build { }` makes each key as a one-frame clip, and a CUT file, which reads the built keys and travels the blade between them. Both headers name the character,
`ik_rig:`, `controls:`, `physics_asset:`, `into:` and `fps:`; the keys file here, with the `Cock` and `Slash` clips of step 2 below and a guard clip of yours at `/Game/MySlash/A_Guard` as their `source=`:

```gcmove
gcmove 1 character:/Game/GraphCodeExamples/BlueEdge_20261013/BP_BlueEdgeMetaHuman part:Body worn:SkeletalMesh
         ik_rig:/Game/GraphCodeExamples/BlueEdge_20261013/IKR_BlueEdgeMetaHuman
         controls:/Game/__MCPTests/SlashCheck/SlashR8FootRig
         physics_asset:/Game/GraphCodeExamples/MetaHumanBody_20261009/PHAT_ClothedReferenceBody
         into:/Game/MySlash fps:120
build {
  A_TP_Cock = $Cock
  A_TP_Slash = $Slash
}
```

This header alone is not a file: the KEYS file is this header **plus every line of step 2 below**, in one file.
Build order: your guard clip at `/Game/MySlash/A_Guard` first (the keys' `source=`), then the keys file, then the cut
file, which reads the built `A_TP_Cock` and `A_TP_Slash`.
The cut file uses the same header, with its own `build { A_TP_Cut = $Cut }`; use your own character, rig and controls. Ask
`gc_describe kind:"move" block:"header"` for what each carries.

1. **The target is a point**, in the body's words: `Bar = point(at=(forward=120, up=121))`.
2. **The two keys**, each a one-frame clip on the same starting pose, both feet planted, the head on the target,
   collision on:

   On the MetaHuman sword rig, `Ball_R` and `Ball_L` are the declared ball-of-foot contacts. Use the same names in `balance(over=)` as in the two `plant()` lines, here `leg_r` and `leg_l`.

   ```gcmove
   Floor = ground(z=0.85)
   Sword = surface(part=Sword)
   Face = frame(bone=head, toward=forward)
   Bar = point(at=(forward=120, up=121))
   # COCK: high and back on the sword side, the arm three quarters out
   CockHand = point(bone=upperarm_r, at=(right=57.2%, back=26.4%, up=39.8%), of=sword3_r, relative=character)
   # END OF SLASH: low-forward and across, past the bar
   SlashHand = point(bone=upperarm_r, at=(left=80.3%, forward=32.6%, down=124.5%), of=sword3_r, relative=character)
   FreeHandSlash = point(bone=upperarm_l, at=(left=14.3%, back=38.9%, down=97.7%), of=arm3_l, relative=character)
   BackWeight = point(at=(left=1.6, back=27.2))
   FrontWeight = point(at=(right=8.5, forward=4.8))
   Cock = clip(source=/Game/MySlash/A_Guard, frames=1) {
     reach(sword3_r, to=$CockHand) [share=0.4]
     plant(leg_r, contact=Ball_R, on=$Floor)
     plant(leg_l, contact=Ball_L, on=$Floor)
     balance(pelvis, over=(leg_r, leg_l), max=35, at=$BackWeight)
     aim(neck, from=$Face, at=$Bar)
     collision(self, $Sword)
   }
   Slash = clip(source=/Game/MySlash/A_Guard, frames=1) {
     reach(sword3_r, to=$SlashHand) [share=0.9]
     reach(arm3_l, to=$FreeHandSlash)
     plant(leg_r, contact=Ball_R, on=$Floor)
     plant(leg_l, contact=Ball_L, on=$Floor)
     balance(pelvis, over=(leg_r, leg_l), max=35, at=$FrontWeight)
     aim(neck, from=$Face, at=$Bar)
     collision(self, $Sword)
   }
   ```

   - **The wind-up is FOLDED.** Its hand is a share of the arm in a direction, from the shoulder at rest, about three
     quarters out. The body joins a little (`[share=0.4]`), the weight goes toward the
     back foot (`at=$BackWeight`). It writes no blade line, no edge and no free arm of its own: the cut's travel lays the blade at every pose, this one included, so a level cut starts with the blade level and pointing back, and this pose looked at on its own shows the stance's blade, not the blade the cut will play. Check the place with the bubble on
     that key (`key:`, [GCMOVE.md](GCMOVE.md)), as for any place.
   - **The end of slash: its place is the bubble's max line toward its direction** ([GCMOVE.md](GCMOVE.md)). The trunk
     joins much more (`[share=0.9]`), the weight goes forward (`at=$FrontWeight`), the free hand goes back by the hip
     (the build does not place it: write the `reach(arm_l_limb, to=$FreeHandSlash)` line yourself, as in the example).
   - **Do not place a hand past the arm's length.** A place past the chain laid straight is not met (THE CHECK BEFORE THE SOLVE,
     `gc_describe kind:"move" block:"constraints"`: "ends at least N cm short"), and it costs the weight: the key's build
     can move it "0.0 cm of the 12.8".
   - **What the example copies**, each from the help's own text (ask the block named):
     - `Floor = ground(z=0.85)`: the floor's height in the character's space ("A `ground` is a HEIGHT and nothing
       else", `block:"places"`); 0.85 is this character's.
     - `balance(..., at=$BackWeight)`: "at= is a preferred horizontal projection in component space or relative to a
       supporting endpoint bone" of the centre of mass; `BackWeight` is a `point(at=)` in the character's space
       (`block:"balance"`, `block:"places"`).
     - `max=35`: "the additional anchor translation budget in centimetres, measured from this sample's ordinary solved
       pose" (`block:"balance"`).
     - `[share=]`: how much the trunk joins the reach, [The body joins a reach](HUMAN-GRASP-AND-REACH.md#the-body-joins-a-reach).
     - A share in a place (`57.2%`, `of=sword3_r`) is "that rig chain's length, its bones laid straight on the reference
       pose (the note gives the length)"; it resolves "on the body's reference pose, where its directions are the
       character's", and "the build notes each one" (`block:"places"`).
   - **The hips and the chest:** nothing is typed for them in the short form. `[share=]` turns the trunk; "No word turns
     the hips with the reach yet" ([HUMAN-GRASP-AND-REACH.md](HUMAN-GRASP-AND-REACH.md#the-body-joins-a-reach)).
3. **Look at both keys from the front, the side and above before any travel**, to check each end pose (a look at a
   pose, not a judgement of the cut: the cut is judged on its path, step 5), and read each key's notes
   ([GCMOVE.md](GCMOVE.md), "Pose the keys before adding constraints or timing", the step that renders each pose). A key that looks wrong is fixed as a pose, never by the travel.
4. **The cut:**

   ```gcmove
   Floor = ground(z=0.85)
   Sword = surface(part=Sword)
   Bar = point(at=(forward=120, up=121))
   Cutting = point(bone=blade_r, at=(85, 0, 0))
   CockK = pose(source=/Game/MySlash/A_TP_Cock, from=reference) {
     plant(leg_r, contact=Ball_R, on=$Floor)
     plant(leg_l, contact=Ball_L, on=$Floor)
   }
   SlashK = pose(source=/Game/MySlash/A_TP_Slash, from=reference) {
     plant(leg_r, contact=Ball_R, on=$Floor)
     plant(leg_l, contact=Ball_L, on=$Floor)
   }
   Keys = pose(steps) { $CockK, $SlashK }
   Cut = clip() {
     $Keys [clock=blade_r]
     travel(blade_r, velocity=12m/s, accel=100%, path=trailing, trail=X)
     reach(sword3_r, from=$Cutting, to=$Bar)
     collision(self, $Sword)
   }
   ```

   - Each file declares its own places, so the cut file repeats the floor, the sword and the target.
   - Each built key is read with `pose(source=<the built key>, from=reference)`, the plants inside it: `from=reference`
     "measures its lines from the skeleton's rest" and is for "a step that says where joints END" (`block:"poses"`).
   - `pose(steps)` of the two runs on the blade's clock, `[clock=blade_r]`. `clip()` has no `frames=`: the travel times
     it (refused is "a clip with no frames= and no pose(steps) following its travel", `block:"constraints"`).
   - `velocity=12m/s, accel=100%` are the travelled bone's. The build says when the asked speed is not reached, for example
     "blade_r passes the contact at 4.77 m/s, not the 12 asked ($Cutting 10.92): neck_01 reaches accel= first".
   - The travel is `path=trailing`: the shortest path with the sword arm turned at each key ("path=trailing is path=shortest plus the arm's turn at the keys"). What it needs
     and what it refuses: ask `gc_describe kind:"move" block:"constraints"`.
   - **The target line** is a reach written in the CLIP, not in a key: `reach(sword3_r, from=$Cutting, to=$Bar)`, its
     `from=` a point declared on the travelled bone, `Cutting = point(bone=blade_r, at=(85, 0, 0))`, the blade's
     cutting point 85 cm along it; 85 is this sword's (the blade bone's +X runs along the blade: "The blade bone" in
     the long form below). The build finds where between the two keys that point passes the target.
     With the contact held on a mark (a `shift(..., to=$Mark)` beside the travel), a trailing cut currently builds slow, so leave the mark out for a full-speed cut.
   - `collision(self, $Sword)` last.
5. **See the path first, then read the build's lines.** A cut is its blade's path, and two stills are only that path's
   ends . Draw the built cut's trails from the
   front, the side and above and judge it there: one line, through the target, from where the cut starts to where it
   ends ([GCMOVE.md](GCMOVE.md), "Judge the motion on its trails"; how to read the
   picture: [VALIDATION.md](VALIDATION.md#judge-a-clip-on-its-trails-and-its-graph)). Show the path before the stills,
   and the stills never alone. Then the lines:
   - **The arc line is the measure of a straight cut.** A straight slash reads: "along one arc through its 3 poses,
     a 179 degree turn about an axis 1.5 cm from upperarm_r, 59.3 cm round: pose 1 to 2 a 166 degree sweep about
     upperarm_r, 58-61 cm out". Straight is the axis at the shoulder and the hand
     at one distance; hooked cuts had the axis 29 to 87 cm off. The two keys alone read: "pose 1 to 2 a 162 degree sweep about upperarm_r, 58-61 cm out".
   - **The contact line** (only with the target line): "passed at 0.4877 s (frame 58.52 at 120 fps), at share 0.828";
     "$Cutting ... passes the contact at 10.92 m/s, its fastest instant 0.482 s (10.97 m/s)". The whole cut: "from rest
     to rest in 0.695 s, blade_r going 182.7 cm along its path".
   - **"is lost"**: "travel(...) of pose(...) is lost: the stored clip plays N cm of the M cm its travel asked". A clip
     that says Built and plays less than its travel has FAILED.
   - **The audit and every WARNING**, word for word: A clean one reads "collision(): looked at between its keys at 120 fps in
     7.5 s: clear"; a bad one names the free forearm on the trunk,
     "'lowerarm_twist_02_l' intersects 'spine_02' by 0.502816 cm". Watch that one: a free forearm on the trunk
     under the cut's collision stopped the trunk and kept it stopped to the last frame. Write the free arm at the end of slash and at the end of momentum, and leave it unwritten at the wind-up.
6. **The optional third pose: the end of momentum** (the hand carried on round past the front leg and
   low, `[share=1.0]`, the free arm out behind, the head down where the blade ends). A slash of three poses takes
   no target line: `Keys = pose(steps) { $CockK, $SlashK, $MomentumK }` with the same travel and collision. Through three poses the travel takes the one circle through the three hand places, so the third place lies on along the same arc: a good one is "pose 2 to 3 a 12 degree
   sweep", and a third place pulled toward the body bends the whole cut off its line. A target line beside three poses was refused, "the middle pose
   is already the contact; drop the reach or the middle pose"; ask the help what the
   installed build takes. Without the target line nothing says the blade cuts the target: "no word ties the blade's
   fastest instant, or the arm's full reach, to the target".
7. **The trailing travel re-poses the sword arm at every key**, so the clip's own first and last frames are what plays, not
   the keys' stills (the arm can differ by up to 156 degrees). Check and join the cut's own first and last frames; the cut itself
   is judged on its path, step 5.

**For a cut of your own** (another line, another character):

1. The target first, as a point.
2. The two hands on the cut's line, either side of the target; the wind-up on the side the cut comes from.
3. Each place is found with the bubble on its key (`key:`, [GCMOVE.md](GCMOVE.md)). That needs the editor: a plan on
   paper cannot place a hand.
4. A share is of the chain's bones laid straight; the key's note gives that length and where each place resolved in
   the character's space (`block:"places"`, quoted in step 2 above).
5. Nothing is written for the blade's line: it is the travel's. At every pose, the wind-up included, the travel lays the blade in the cut's own plane, so a level cut starts with the blade level and pointing back; a wind-up pose looked at on its own shows the stance's blade, not the one the cut plays.
6. The build says how far the swing passes from the target. On record: "the poses do not swing through $Bar: the hand
   passes 26.6 cm from where the contact needs it at its nearest (at share 0.984 of the path; over 25 cm refuses):
   move a pose's hand".

**When the build refuses.** The cut's refusals name a pose and, where the build could work it out, which way to move that pose's hand. Read them in this order, then move the hand and build the key and the cut again:
- "the arm cannot hold the blade trailing in the cut's plane" says first what stops it: the joint axis, where the pose would stand on it and its stop (on a rig whose shoulder has `twists_raised=`, the stop "at elevation e"). Then "the way that gives the pose's hand room fastest" is a direction in your own words (right or left, forward or back, up or down, as `at=(right=, forward=, up=)` is written); "try moving the pose's hand about N cm" is the first place along it where a turn of the arm lays the blade trailing, with how far the arm reaches there. The sentence also says how the build takes the pose there: with every joint 13.5 degrees inside its stops it takes it silently; with 5.0 or more, with a warning; with less, the pose keeps the answer of the key rule. If the way ends before any place works, or the arm would be straight first, it says so, and the pose needs a different swing.
- The search gives up after 3 seconds and says so; the place it names is then the first it found, not the best.
- Move that pose's hand that way by about that much, rebuild the key, then the cut. The rebuilt key may stand its shoulder elsewhere, so the next refusal may name a different place.
- Before a refusal that is between two poses ("are a turn apart", "no way round for the elbow keeps ... in their ranges all the way", or a forearm that jumps between neighbouring frames), the build tries those two poses' other arm answers (nearest their plane first, then the least twist; at most 40 tries, none started later than 5 seconds) and builds with a combination that works. It then says so in a note that begins "the arm took another of its answers: at <pose> its first answer was ...", and gives how many tries it walked. It never runs for a cut that writes its target; those are refused as before. When nothing works, the refusal is the old one plus what was tried. Limit: the wind-up blade may then lie 50 to 60 degrees off the cut's plane, which the note states; read it and look at the trail.
- "a turn apart" says which pose's hand to move, which way and about how far: "<From> and <To> are a turn apart: ...; move <P>'s hand about <n> cm (<parts>) ... Rebuild that key, then the cut; the rebuilt key may stand its shoulder elsewhere, and the cut may then name a different place". Where no place within 35 cm (or before the arm is straight) un-winds it, it says "there is no place to move <P>'s hand to that un-winds it" (or names the other pose's hand if one works), and where none does, that "a pose between <From> and <To> is what is left to try (this build does not try one)". The refusal for a forearm that jumps between two poses still ends "(this build cannot yet say which way)": move that pose's hand until the two poses' forearms lie closer, and build again. Following the advice once may lead to a different refusal (for example "no way round for the elbow keeps upperarm_r, lowerarm_r and hand_r in their ranges all the way, up to 96.9 degrees past them"): read each in turn.

#### The blade bone, the sword chain, the bubble's call and measuring places

A cut starts from the short form above. What follows holds for any cut: the blade bone and the sword chain a rig needs, the bubble's call, measuring places, and the steps after the keys.

- **The blade bone.** Give the held blade a bone of its own in the character's `.gcrig`, on the bone the sword rides,
  turned so its +X runs along the blade and its +Z faces the edge: `blade_grip_r = palm_r [at=(0, 0, 0), toward=Z,
  up=Y, bone=blade_r]` for a sword hanging at `palm_grip_r` with its blade along +Z and its edge +Y (toward the
  fingers). Every pose then
  names the blade itself, `frame(bone=blade_r, toward=+X, up=+Z)`, and no clip restates which axis of the grip
  socket is the blade. It is a skinless leaf like `palm_r`: it adds no reach to the arm.

- **The three-bone arm.** `sword3_r = upperarm_r -> lowerarm_r -> hand_r` reaches the blade's frame; an `aim` on
  `upperarm_r` before it chooses which side the elbow goes. When no elbow inside the arm's ranges brings both the place
  and the edge, the build reports the miss in cm and degrees; move the place or the elbow's side, not the wrist.

- **The chain.** A reach or aim from a held thing needs a chain whose end bone carries the bone the thing rides.
  A MetaHuman's `arm_r` ends at `middle_metacarpal_r`, which does not carry `palm_r`; add
  `sword_r = clavicle_r -> upperarm_r -> lowerarm_r -> hand_r` to the character's `.gcrig`. Do not end it at the
  skinless carrier (`palm_r`): it has no limits, and IK spins the sword in the hand.

- **Measure the places.** A guessed grip 10 cm nearer can put the closed fingers on the belly, and collision pushes the
  arm out. In a deep lunge the front thigh is level: a hand landing below the belt meets it.

- **Find the hand's place for a blade angle with the bubble, not by guessing.** Draw it on the key's SOURCE pose (the
  clip's `source=` at its frame), naming the arm's first joint AND the blade bone: `gc_render` with
  `highlights:[{type:"bones", of:["upperarm_r","blade_r"], draw:["bubble"], rig:"<IK rig>", size:"full", aim:"(forward, down=55)",
  key:"<your .gcmove's path>:<the key's clip>"}]`. `key:` reads that clip's reach `[share=]`, balance and plants, so the trunk turns
  and the hips rise or sink as its build does (without `key:`, pass the share yourself as `share:0.6`). Bright is where the hand
  holds the blade that way with every joint in range (the picture tries the joints only; the body, the sword and the key's
  build are tried on the points you ask); ask a bright point (`mode:"ask"`,
  `points:[{name, pixel, depth:0, bubble:"upperarm_r"}]`, depth 1 for the far side of the sphere) and write the
  `frame(at=..., toward=...)` line it answers. With `key:` the ask also BUILDS that key with this arm's reach moved to the place,
  nothing saved: its `build` is the build's own answer, "accepted" or why not (refused, the hand stopped short, the arm
  past its ranges), and the one to trust. The picture cannot carry the build's balance, which can move the shoulder by centimetres: a place the picture shows bright can be refused with the hilt in the forearm, and the ask says so. The answer also gives the
  point's MAX EXTENSION: along the line from the sphere's centre through it, the farthest place that still holds, with its line and
  the arm's joints; ask again with `{name, bubble:"upperarm_r", toward:"(down, forward=38)", distance:50}` (no `distance`: the max
  extension) and no new render, so several directions can be tried in one ask. **Write the MAX EXTENSION as the place, every
  time**: ask with `toward:` and no
  `distance`, and copy its max line. A place a few centimetres inside it, or a facing the bubble did not test, leaves the solver to
  fold the wrist and the elbow however it can, leaving the wrist bent and the elbow half bent. The angle is the bubble's `aim:`; an empty
  hand takes the max line as `point(at=...)`, the hand as the forearm carries it there. Name the blade: with
  `of:["sword3_r"]` the aim is tested on the hand bone (its legend says "holds hand_r pointing") and no blade angle reads true. Start
  at `size:"full"`: a cut is held with the arm long, and a smaller sphere finds places only with the elbow bent and the forearm's twist
  at its stop, which reads as an awkward hold. With this grip (the blade
  55 deg off the forearm, the wrist +-15) a long arm holds a level blade at hip height, not at the chest. The combined bubble with the
  sword tried takes 30-40 s a view: past the bridge's 30 s the call times out but the picture still lands, and its capture id asks as usual.

**After the keys**

4. **Constraints:** both feet planted. As the hips turn into the cut, the back leg reaches its hip-extension stop and
   falls short; lift the back heel (`swing(foot_l, axis=fold, by=-25)`: on the MetaHuman the ankle's fold - points the
   foot) and give the back toe joint its range. Add
   `collision(self)` last; over a whole travel it is slow.
   **Turn the hips in the travel clip, not in a one-frame key**: a plant seats a
   foot where its clip's FIRST frame carries it, so a pelvis turned in a key's only frame carries the front foot off its
   sole (`no_sole`). (A plant whose foot has no facet as posed stands it on the sole of the key's base pose, its `source=` frame or else the reference pose, and the build says so; a base pose with none still refuses. The hips are still best turned in the travel clip.) Write `swing(pelvis, axis=twist, by=<profile 0 -> the turn>)` in the clip that travels the keys,
   over the feet the keys plant, with the trunk turned back by as much (`swing($Trunk, axis=twist, ...)` with the
   spine shares above) so the shoulder and the arm's path stay the keys'; ease the profile so the hips peak before the
   blade.

5. **Speed:** a cut eases off the cock, is fastest about two thirds through, and stops hard at the landing. Time the
   travel by effort, `$Swing [accel=80%]` with `Swing = pose(steps) { $Start $End }` (POSES.md, "Time the travel by
   effort"), or shape the end pose's amount curve by hand (POSES.md's `Strike` profile: shoulder
   peak 721 deg/s at 0.19 s of a 0.4 s cut, then a hard stop).

   **For a game, split the cut per action first** ([ANIMATION-LAYERS.md](ANIMATION-LAYERS.md) "Attacks and combos:
   one clip per action"): a rise, a downcut and the guard as separate clips joined by a montage's sections and
   blends avoid most of what follows. The rest of this step is for a cut that must stay one continuous take.

   **A hard landing on a cut of several poses.** One effort-timed `pose(steps)` has ONE ramp for its whole travel. Where a joint turns back at a
   middle pose at speed (the cock between a turnover and a downcut), the law widens that ramp (to 4x, 0.2 s) for the whole
   travel, and the landing fades out over it: the blade is fastest a quarter into the downcut and eases into the floor,
   which reads as a placement, not a cut. The notes say it (`the ramp needed widening past 4x`); the solved-path capture
   says which joint. Two things fix it:
   - **Rest an instant where the cut turns back:** a `[pace=]` profile touching 0 at that pose
     (`Beats = profile(0=1, 0.63=1, 0.6667=0, 0.70=1, 1=1)` for the third of four poses) splits the travel into stages,
     each with its own clock and ramp (`in 2 stages, ... at rest between them`). Rest only where a real cut turns back:
     a rest at the top of the rise too made the turnover the cut's longest beat.
   - **Give the striking arm an athlete's ramp:** the template shoulder's `ramp=0.05` is a low-confidence reference value. A
     ballistic arm builds its push in 23-24 ms, so the sword arm's `upperarm_r` takes `ramp=0.025` in the character's own
     `.gcrig`, speed and acceleration unchanged. The downcut then lands in ~0.25 s on a 0.07 s ramp and holds.
   - **The middle of a downcut needs no key.** A passing "strike" key bends the arm's path and slows the cut; the direct path
     already passes the blade level at full extension. If a strike pose is wanted, put the hand on the nearly straight arm's
     line (ahead and a little below the shoulder) and let the wrist's 15 deg give the blade's last angle: a hand nearer than
     that asks the forearm to drop from a level upper arm and turns the shoulder past its stop.
   - **Coming back to the guard:** a straight path from a centre landing to a low-left guard sweeps the blade through the
     front leg, and round the outside of that leg is beyond the arm's reach. The cut's own path reversed (landing ->
     cock -> top -> guard) stays inside every limit; play it as a flourish at a lower effort.

**Traps:**

- **Finding the end by tuning angles inside one effort-timed swing.** Build and look at the end pose first.
- **Turning the upper arm in while the elbow is still bent** sweeps the forearm and the blade across the face. The
  turn in comes late, after the elbow has opened, as in a throw (above).
- **Wrist signs measured in another pose.** Fold + and side - tipped the blade forward at a low guard, but on the
  turned-in, palm-down arm at the landing they swung it back to hanging straight down. The grip's `let_go` sets the wrist and the declared blade and edge set the rest ("A held blade in a key pose" above); never type wrist signs.
- **A keyed angle as an offset.** `at(..., angle=)` sets the joint's reading and replaces that turn
  ([ANIMATION.md](ANIMATION.md#pass-through-a-pose-without-timing-it-transition-poses)).

## What is not known yet

- **Fleisig's pitching checklist values** (stride, lead knee, elbow, external rotation, abduction at foot contact, youth and
  high-school figures) are not given here.
- **The boxing order** (leg drive, hip, shoulder, arm) with timings has no source here.
- **Other throws and kicks.** Only overarm baseball pitching is covered in detail. Putnam 1993 and the golf row say the
  outward order holds for other striking skills, with no numbers here.
- **Pelvis and trunk peak timing** is two different sets (25-39% / 51-52% against 12% / 36%), not reconciled.
- **Not in GraphCode:** a throw, a release event, a fall, dynamic balance (momentum). For timing a travel by effort, lead and
  lag, and the shape of the speed along a travel, see POSES.md, "Time the travel by effort".
- **The struck side is built:** a strike that lands on another person goes in with no stop and comes back, the struck head
  and neck give from the base of the neck and come back, and a lean the feet cannot hold takes one step, none of it written as
  a line (GCMOVE.md, the row for reaching ANOTHER PERSON). A fall is not.
- **Available:** `solid=collision` with several strictly separated enabled convex hulls, such as a sword's handle and blade.
  Each hull must be closed and convex; overlapping or touching hulls are refused by name.

## Sources

Each entry gives the author, year, journal where recorded, title or **topic label** (a label describes the subject when the
full title was not retained) and source URL. Full text, abstract and secondary say what was read.

- Tanaka et al. 2020. Stride and joint angles in high-school pitchers (topic label). *Orthopaedic Journal of Sports
  Medicine*. Full text, Table 1 and methods; PMC7745573.
  [Full text](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC7745573/fullTextXML).
- Giordano et al. 2024. Markerless in-game pitching kinematics (topic label). *Orthopaedic Journal of Sports
  Medicine*. Full text, results tables; PMC11544755.
  [Full text](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11544755/fullTextXML).
- Orishimo et al. 2023. Hip–shoulder separation and pelvis/trunk peak timing (topic label). *Journal of Strength and
  Conditioning Research*. Abstract; PMID 35836313.
  [Abstract record](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:35836313%20AND%20SRC:MED&resultType=core&format=json).
- Johnson et al. 2026. Sport specialization and pitching hip–shoulder separation (topic label). *Sports Health*.
  Abstract in a result list; the retained lookup calls for `&pageSize=25` to show the relevant result.
  [Retained lookup](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=(ABSTRACT:%22hip-shoulder%20separation%22%20OR%20ABSTRACT:%22pelvis-trunk%20separation%22%20OR%20ABSTRACT:%22hip%20shoulder%20separation%22)%20AND%20(pitch*%20OR%20throw*)&resultType=core&format=json).
- Seroyer et al. 2010. Pitching kinetic chain, phase timing and joint positions (topic label). *Sports Health*.
  Review, full text; the numerical rows use secondary text and Table 1; PMC3445080.
  [Review full text](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC3445080/fullTextXML).
- Fleisig et al. 1999. Kinematic and kinetic comparison of baseball pitching among various levels of development.
  *Journal of Biomechanics*. Abstract; no angle values supplied in the retained abstract.
  [Abstract lookup](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22kinematic%20and%20kinetic%20comparison%20of%20baseball%20pitching%20among%20various%20levels%20of%20development%22&resultType=core&format=json).
- Scarborough et al. 2020. Order of segment peak angular velocity in pitching (topic label). Abstract. The retained
  combined lookup contains records 30213227 and 21309298; it also serves the separate Tinmark entry below.
  [Retained abstract lookup](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:30213227%20OR%20EXT_ID:21309298&resultType=core&format=json).
- Tinmark et al. 2010. Pelvis, torso and hand peak-speed sequence in golf (topic label). Abstract.
  [Retained abstract lookup](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:30213227%20OR%20EXT_ID:21309298&resultType=core&format=json).
- Aguinaldo et al. 2007. Upper trunk rotation on shoulder joint torque (title fragment retained). Abstract.
  [Abstract lookup](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22upper%20trunk%20rotation%20on%20shoulder%20joint%20torque%22&resultType=core&format=json).
- Putnam. 1993. Sequential motions of body segments in striking and throwing skills (title fragment retained).
  *Journal of Biomechanics*. Review, abstract.
  [Abstract lookup](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22sequential%20motions%20of%20body%20segments%20in%20striking%20and%20throwing%20skills%22&resultType=core&format=json).
- Vences Brito et al. 2011. Karate straight-punch movement and muscle activity (topic label). Abstract. The retained
  combined lookup contains records 22005009 and 21560747; it also serves the separate boxing entry below.
  [Retained abstract lookup](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:22005009%20OR%20EXT_ID:21560747&resultType=core&format=json).
- Piorkowski, Lees, Barton. 2011. Boxing punch speed and time to contact (topic label). Abstract.
  [Retained abstract lookup](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:22005009%20OR%20EXT_ID:21560747&resultType=core&format=json).
- Csákvári et al. 2025. Reverse-punch execution and muscle onsets (topic label). *Sports*. Full text, results and
  discussion; one subject; PMC12300276.
  [Full text](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12300276/fullTextXML).
- Whiting et al. 1988. Upper extremity movements in boxing (title fragment retained). Abstract.
  [Abstract lookup](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22upper%20extremity%20movements%20in%20boxing%22&resultType=core&format=json).
- Liu et al. 2022. Lead straight-punch speed and reported overall time (topic label). *Frontiers in Physiology*.
  Full text, results; PMC9798280. The reported time's definition remains unresolved, as stated above.
  [Full text](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9798280/fullTextXML).
- Rinaldi et al. 2018. Junzuki punch force and impact joint angles (topic label). Abstract; PMID 29609507.
  [Abstract record](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:29609507%20AND%20SRC:MED&resultType=core&format=json).

