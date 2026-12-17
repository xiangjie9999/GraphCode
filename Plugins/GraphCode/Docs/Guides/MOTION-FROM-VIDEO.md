# Motion from a video

A video generator reads a short film of one person and returns a **take**: that performance as a whole-body motion at 30 frames
a second, with the moments each foot touches the floor. The take becomes a clip on your character, and you put Move's lines on
top of it. Use it for a precise, specific or unusual human motion that the user can film or find on video: a particular punch, a
dance, a sport move. A common action (walk, run, wave, sit) is quicker from a sentence ([Generated motion](GENERATED-MOTION.md)),
and an animal or a creature is written in Move ([GCMOVE.md](GCMOVE.md)). [Choose the route](CAPABILITY-MAP.md#choose-the-route-for-a-human-or-animal-motion)
with the user.

The generator runs on the user's own machine, with their own accounts and licences. Set it up with
[GENERATED-MOTION-SETUP.md](GENERATED-MOTION-SETUP.md#set-up-motion-from-video).

## The workflow

1. **Ask the user; do not decide alone.**
   - Tell them the difference first: video to motion is more complete, giving the exact motion filmed, whole body, any
     move a person can do. Text to motion is more convenient and flexible, with no filming, and a reworded prompt gives a new
     variation in minutes.
   - "Would you like to make this from a video (video to motion)?" It gives the exact motion they film. They supply a video of
     one person, whole body in view, and set up the generator on their machine with their own licences.
   - "Or from a text prompt (Kimodo, no video needed)?" They supply a prompt and set up the generator
     ([GENERATED-MOTION.md](GENERATED-MOTION.md)). Offer to make the same motion both ways so they compare the clips and pick;
     both go through the same GraphCode clean-up.
   - "Should GraphCode clean it up (shared stance, loop, collision fix)?" It ends every strike on one guard, loops an idle and
     keeps hands out of the body. They supply nothing more.
2. **Get the video and set up the tools.** [GENERATED-MOTION-SETUP.md](GENERATED-MOTION-SETUP.md#set-up-motion-from-video);
   what to ask for is under [Tell the user what to supply](#tell-the-user-what-to-supply).
3. **Write the clip.** `Punch = clip(video='Captures/Jab.mp4', start=1.2s, frames=55) { ... }` in a `gcmove 2` file whose
   header names the video generator; the build asks it for the take and puts the motion on the character
   ([Write a clip from a video](#write-a-clip-from-a-video)).
4. **Clean up with GraphCode Move.** Lines in the clip's body ([layer lines](#layer-lines-on-a-take)), `[stance=$Guard]` and
   `[loop]` ([stance and loop](#loop-a-take-or-end-it-on-a-stance)), `collision(self, hull=(Face, head))`
   ([collision](#keep-a-take-out-of-the-body-collision)).
5. **Play it in the game.** An Animation Blueprint loops the idle and each strike is a montage on `DefaultSlot`
   ([strikes that share one guard](#strikes-that-share-one-guard)).

Everything from the smallest example down is the detail behind these steps.

## The smallest example: a take with the head lifted

A filmed take can come out with the head bowed or tilted. This file starts from the take's clip on the character and lifts the
chin 17.5 degrees in all, a third at each of the three neck joints. The take's own head motion is kept; the lines are added to it.

```gcmove
gcmove 1 character:/Game/Hero/BP_Hero part:Body worn:SkeletalMesh
         ik_rig:/Game/Hero/IK_Hero
         controls:/Game/Hero/HeroBody
         physics_asset:/Game/Hero/PHAT_Hero
         presets:/GraphCodeMove/Presets/Human/HumanBody
         into:/Game/Hero/Anims fps:30
build {
  A_PunchChinUp = $PunchChinUp
}
ChinUp = pose(up=0.0) {
  swing(neck_01, axis=fold, by=$up * -0.3333)
  swing(neck_02, axis=fold, by=$up * -0.3333)
  swing(head, axis=fold, by=$up * -0.3334)
}
PunchChinUp = clip(source=/Game/Hero/Takes/A_Punch_Hero) {
  $ChinUp(up=17.5)
}
```

Replace the character, rig and take paths with the project's own. `source=` is the take's clip: any non-additive animation on
the character's skeleton. Save the file under `Content/`.

## Layer lines on a take

**Write, build, see, change.**

1. Write the file above, with the take as `source=`.
2. Check it: `unreal_gc_apply` on the file's package path with `dry_run:true`, and read the notes and warnings. Build it with
   `dry_run:false` and `create:true` for a new asset.
3. See it: play the built clip, or render it side-on (`unreal_gc_render`; ask its `help` for `animation`) and watch the head
   through the whole motion, not at one frame.
4. Change one number and build again.

**Spelling and knobs.**

| Write | What it does |
|---|---|
| `clip(source=<animation path>) { ... }` | Starts from the take's motion. Lines in the body are added on top; the take keeps every bone and curve the lines do not touch. Omit `frames=` to keep the take's length |
| `swing(<bone>, axis=fold \| side \| twist, by=<degrees>)` | Turns a joint by an amount added to the take. The axis names are the rig's own, so `fold` on a neck bends it forward or back. A number holds for the whole clip; `by=$Name` follows a `profile(...)` over the clip |
| `Name = pose(up=0.0) { ... }` and `$Name(up=17.5)` | A reusable set of lines with a value you pass in. A value you do not pass takes the default written in `pose(...)` |
| Lines on one bone | Stack in written order, each on top of the one before |

On this rig a negative `by` on a neck `fold` lifts the chin. The rig declares which way each axis closes, so read the sign off a
render and do not assume it. The take's own head is part of the picture: lift the chin by what you can see, not by a number from
another take.

**Common refusals and warnings.**

- `joint limit: 'neck_01' clamped by up to N degrees`: the take plus your lines ask a joint past the rig's stop, and the build
  holds it at the stop. Lower the number or share it over more joints.
- A bone the rig lacks is refused, and a near miss in case is refused with the rig's spelling.
- `NOT CLEAR OF THE BODY` with a list of pairs: the take puts a part inside the body. Add `collision(self)` to the clip body and
  build again.

## Tell the user what to supply

Say this before you start:

- **A video file on their machine** (`.mp4`, `.mov`, `.m4v`, `.avi`, `.mkv` or `.webm`), with the performer's whole body in view
  and the feet visible. One person is simplest. The take is as long as the span you ask for, at most 900 frames (30 seconds).
- **Which part of it.** Where it starts (`start=1.2s`) and how long (`frames=`, at the file's fps).
- **Whether the camera moved.** A locked-off shot is the default. A moving camera is `camera=moving` and needs the optional
  camera model from the setup.
- **If several people are in view, one point on the picture** where the performer stands on the start frame.
- **Their own licences.** The setup lists each model, its source and a link to its licence; it asks nothing. GraphCode ships no model. Each model comes with its own licence; the user reads it, decides and accepts it themselves.

## Write a clip from a video

```gcmove
gcmove 2 character:/Game/Hero/BP_Hero part:Body into:/Game/Hero/Anims fps:30 generator:flowhmr
build {
  A_Punch = $Punch [stance=$Guard]
}
Floor = ground(z=0)
Punch = clip(video='Captures/Jab.mp4', start=1.2s, frames=55, camera=fixed) {
  plant(leg_l, on=$Floor, roll=(Heel_L, Ball_L, Toe_L))
  plant(leg_r, on=$Floor, roll=(Heel_R, Ball_R, Toe_R))
}
```

| Write | What it does |
|---|---|
| `video='<path>'` | The recording, quoted, relative to the project folder. Required. |
| `frames=N` | The clip's length at the file's fps, as on every clip. Required. The video is read from `start=` for N/fps seconds. |
| `start=1.2s` or `start=frame(36)` | Where the clip begins on the video, in seconds or a frame at the file's fps. Default 0. |
| `camera=fixed` or `camera=moving` | Whether the camera moved. Default `fixed`. |
| `person=(x, y)` | When several people are in view: a point on the picture at the clip's first frame, 0 to 1 from the top-left. Without it the model picks, and the build note says whom. |
| `seed=N` | As on a prompt clip. Default 1. |

The first build asks the generator and keeps the take; the note says how long it took and which stretch of the video the
person is followed over. A later build with the same request reuses the kept take and asks nothing, even with no generator
running. The request is the video's content with these settings, so a moved or renamed file finds its take and a changed
file asks again. A dry run asks nothing. `generator:(kimodo,flowhmr)` lists both routes in one file: prompt clips ask the
text generator, video clips the video one. A video clip takes no `keys=`, `from=`, `source=`, `speech=`, `repeat=` or
`travel()`: the motion is the one filmed.

## The request

The build writes this request from the clip line. A tool that talks to the generator directly sends the same fields and no
others (a `prompt` is refused: this generator reads a video).

| Field | Meaning | Default |
|---|---|---|
| `video` | The absolute path of the file, on this machine's own drives | required |
| `video_sha256` | The file's SHA-256, 64 lower-case hex digits | required |
| `start` | First frame, at 30 fps, on the video as displayed | `0` |
| `frames` | How many frames from `start`: a whole number from 2 to 900 | required |
| `person` | `[x, y]`: a point on the picture at frame `start`, each from 0 to 1 of the width and height from the top-left | the model's own pick |
| `camera` | `"fixed"` or `"moving"` | `"moving"` (a clip sends `"fixed"` unless it says `camera=moving`) |
| `seed` | A whole number; sample `i` of a request uses `seed + i` | `1` |
| `samples` | How many takes to make, 1 to 16 | `1` |

A request's identity is the video's content, not its path, so a moved or renamed file is the same request. A request returns
`take_00.glb` (the motion on the generator's skeleton) and `take_00.json` (its record) under the generator's takes folder.

**Refusals, each one sentence.**

```text
there is no video file at <path>
<path> is not a video this generator reads (.mp4, .mov, .avi, .mkv, .webm, .m4v)
the video <path> changed after the request was made (its SHA-256 is not the request's); build again
the request needs 'frames', how many frames of the video to take from 'start'
frames <N> is more than this generator's longest motion, 900 frames
this install has no camera model, so it cannot follow a moving camera; if the camera did not move, write camera=fixed ("camera": "fixed"), else add the camera model in its setup
no person the model follows is at (<x>, <y>) on frame <N>; the nearest is in the box from (<x>, <y>) to (<x>, <y>), <d> of the picture away
the person is followed from frame <A> to <B> of the video (at 30 fps); the request asks for frames <C> to <D>
```

The last one means the performer leaves the picture or enters late. Ask for frames inside the span it names.

## What a take is

- **30 frames a second**, whatever the video's own rate.
- **One neutral body for every video.** The performer's height and proportions are not kept: the take carries the body's path
  and the pose of every joint, and Move solves the angles again on your character.
- **It faces forward at its first frame, with the root's ground point at the origin.** The performer's facing in the picture
  does not matter.
- **Foot contacts.** The take records when each heel and toe is down, as the text generator's does, so planted feet work the
  same way ([GENERATED-MOTION.md](GENERATED-MOTION.md)).
- **Time.** A three-second clip takes one to two minutes on a 16 GB card, and the model needs about half a minute to load first.

## Using the clip

- Play it as it is, through an AnimBP, a montage or Sequencer.
- **A motion-capture clip works the same way.** Import a glTF clip onto a skeleton with `gc_import` and use it like any built
  clip; export a clip as glTF the same way. To see where each bone is on a take, draw every bone on a render (`gc_render` with
  `highlights` of `type:"bones"`).
- **Or key a `.gcmove` from it, and let GraphCode finish it.** `pose(source=<the take>, at=frame(7))` is the take's pose at
  that moment (`at=` takes a fraction of the clip, `frame(n)` or seconds, `0.9s`; without it, the clip's last frame), and
  `bones=` takes only some bones (`gc_describe kind:"move" block:"poses"`). Keyed this way, a take gets everything a
  `.gcmove` key gets: each foot down at that moment planted (held on its print, rolling, no slide), the body carried by
  the planted feet at a `travel(root, velocity=)` speed, the rig's joint limits held between keys, and, on a character
  with hull bodies (`physics_asset() [bodies=hull]` in its rig's build), `collision(self)`; the floor is the plants'
  (a paw's hull stands proud of its skin, so a floor listed in `collision()` meets every planted paw). `balance()` suits a
  take of a stance, a reach or a landing; a walk is held up by moving, and balance refuses the moments only two feet on
  one side are down. Take the take in place (its root at rest) as the source of keys: the travel moves the body.
- **The moments come from the take, not from typing.** The take's `contacts` say when each foot lands and which feet are down
  then. Key the landings and GraphCode draws the motion between (cleaner and editable; the swing paths are GraphCode's), or key a
  moment every few frames and the take's own motion is kept, its contacts held by GraphCode.
- To start a clip from a prompt, or to generate motion between your own Move poses, use [Generated motion](GENERATED-MOTION.md).

## Play a take faster, part by part, and turn it to face

A take plays at the speed the performer moved, which is often rehearsal speed, and faces forward only at its first frame.
Both are written on the clip that plays it, and everything else in the clip (plants, contact curves, `collision()`, aims and
`[stance=]`) reads the take as the clip plays it. COMBAT1's M1 cut at game speed (`Content/Combat1/Takes/C1_M1Fast.gcmove`):

```gcmove
Opponent = point(at=(forward=200, up=150))
Chest = point(bone=spine_05, at=(forward=60))
M1Fast = clip(source=/Game/Combat1/Takes/A_C1_M1Take, seconds=(frame(42)=0.3, frame(57)=(0.18, pace=Preset.Flat), frame(90)=0.3, 100%=0)) {
  aim(root, point=$Chest, at=$Opponent, about=up) [key=frame(50)]
  plant(leg_l, on=$Floor, roll=(Heel_L, Ball_L, Toe_L), weight=$LeftDown)
  plant(leg_r, on=$Floor, roll=(Heel_R, Ball_R, Toe_R), weight=$RightDown)
}
```

- **Find the stretches on the take's speed graph**, not in the video's frame numbers: `gc_render` the take with
  `highlights:[{type:"trails", of:["hand_r"], graph:"place"}]`. M1's wind-up ends at frame 42, its cut at 57 (fastest at 50),
  and it holds still to 90.
- **`seconds=(...)`**: one entry per stretch, named by the moment that ENDS it (the take's own, as filmed: `frame(42)`, `1.4s`
  or `35%`; `100%` is its last frame), and the seconds it plays in. Above, the wind-up (1.4 s) plays in 0.3 s, the cut (0.5 s)
  in 0.18 s, the hold (1.1 s) in 0.3 s, and `100%=0` removes the rest, the take's own way home, so `[stance=$Idle]` brings it
  home. A stretch left as filmed before a changed one still gets its entry: its frames divided by the take's frame rate (30
  for a video take; 24 frames: `0.8`). `0` cuts a stretch out and the join is crossfaded. The speed eases through every
  moment with no step, so each moment's pose is reached at its played second (to the nearest frame) and the speed the build
  prints for a stretch is its average. Do not write `frames=`: the stretches give the length.
- **A stretch says how it plays in one of three ways**, and may add its pace, `(<timing>, pace=Preset.<Name>)`:
  - its seconds: `frame(57)=0.18`;
  - its average speed as a share of the filmed: `frame(90)=(speed=250%)`;
  - the clip second its moment lands at: `frame(50)=(arrive=0.42s)`.

  Without `pace=`, the speed runs as one smooth curve through the moments. A stretch between two faster ones therefore
  dips in its middle: the cut above would play at about 2.3x, not 2.8x. `Preset.Flat` keeps a stretch at one speed;
  `Preset.Even` is slow-fast-slow; `Preset.EaseIn` starts from rest; `Preset.EaseOut` comes to rest at its end, so write it
  before a hold. `Preset.FastStop` and `Preset.FastStart` put the peak late or early.
- **Hold, play back, repeat.** The same moment written again holds that frame for its seconds, with the motion arriving
  at full speed and freezing: `frame(50)=0.18, frame(50)=0.06` is a hit stop. An earlier moment plays the take backwards
  to it: `frame(60)=0.5, frame(48)=0.2` pulls the blade back. A `0` jumps there, forward or back, so
  `frame(60)=0.5, frame(48)=0, frame(60)=0.5` plays a stretch twice. After the last entry the take plays forward to its
  end, unless that entry is `100%=0`. `[key=<moment>]` is the first time the clip passes that moment.
- **Timing a caller sets**: any value may be a clip value, as `source_rate=$Rate` is. With
  `M1 = clip(source=..., Pause=0.06, seconds=(frame(50)=0.18, frame(50)=$Pause, 100%=0))`, a caller plays `$M1(Pause=0.12)`.
  A speed value is in percent (`Fast=250` for `(speed=$Fast)`).
- **`aim(root, ..., about=up) [key=<moment>]`** turns the whole take about up, once. `[key=]` here names the take's moment
  (as filmed) the turn is measured at. With `at=`, the point is put on the line from where the take stands at its first
  frame to the target, at that moment: the chest above is squared to the opponent at the hit. Aim the body, not the blade's
  tip: the cut's own arc carries the tip across him, and turning the body far enough to put the tip on his line turns a
  planted foot further than a return step may turn it back (30 degrees). With a
  point and `toward=`, the way the point stands from its bone is turned onto the direction: a chest point
  `point(bone=spine_05, at=(forward=60))` with `toward=forward` faces the chest forward. With no `point=`,
  `aim(root, toward=(forward, right=35), about=up) [key=frame(0)]` turns it 35 degrees to the character's own right, which
  also turns a take that faces away all along. The turn grows along a smoothstep from none at the first frame to all of it
  at the key and holds after, so a take that starts on the idle still starts on it; `[key=frame(0)]` turns every frame by all
  of it. `weight=$Profile` replaces that, and the point is on its mark only where the weight is 1. One per clip. The build
  says the angle.
- **The return home is unturned.** `[stance=$Idle]` brings a turned take home to the pose as written, and refuses a planted
  foot that ends turned more than 30 degrees from its place: for a larger turn, bring `weight=` back to 0 before the end.
- Judge the result on the blade's or the hand's trail and speed graph (`gc_render`), not on frames.

## Loop a take, or end it on a stance

A take rarely ends where it starts. Two flags on the build line bring it back. This fragment adds to a file like the one
above; `$Punch` and `$Hook` are `clip(source=<take>)` clips with `plant()` lines on `$Floor`.

```gcmove
build {
  A_Punch = $Punch [stance=$Guard]
  A_Hook = $Hook [stance=$Guard]
  A_GuardIdle = $GuardIdle [loop]
}
Floor = ground(z=0)
Guard = pose(source=/Game/Hero/Takes/A_Punch_Hero, at=frame(18), from=reference) { }
GuardIdle = clip(frames=90) {
  $Guard
  plant(leg_l, on=$Floor, roll=(Heel_L, Ball_L, Toe_L))
  plant(leg_r, on=$Floor, roll=(Heel_R, Ball_R, Toe_R))
}
```

| Write | What it does |
|---|---|
| `$Take [loop]` | A take that ends where it starts loops as a cycle. A take with `plant()` lines that ends elsewhere plays, then returns to its first frame: Move adds the frames back, and a planted foot that ended away from its place slides or steps back, as the take itself moved that foot. A take without plants, or under physics, is not returned and jumps at its seam. |
| `Guard = pose(source=<take>, at=..., from=reference) { }` | A stance: one moment of a take, declared in this file. Its source may be another take than the clips that end on it. Pick a moment where both feet stand flat and still, and keep the `{ }` empty: lines written there are not part of the stance. |
| `$Take [stance=$Guard]` | The take plays, then goes on to the stance instead of to its own first frame, so every take that ends on `$Guard` ends in the same pose. A planted foot whose place differs takes a real step (lift, travel, land); a small gap slides while planted. A take without plants eases into it. An idle that holds `$Guard` with `[loop]` stands in that pose too. To start a take from the guard, see [Start a strike from the guard](#start-a-strike-from-the-guard). |

**Cut the take where it has come to rest, with its planted feet down.** The return is refused when a hand or foot is still
moving fast at the last frame, when a planted foot is off the floor there, or when a planted foot ends turned more than 30
degrees from its place.

The build then measures the returned last frame against the stance, or against the first frame for `[loop]`, and refuses a
take that lands too far from it. A bone the clip's own lines do not move fails when it ends further away than one and a half
times its largest move in one frame. A planted foot fails past 1 cm. With `[stance=]`, a `roll=` foot also fails when turned
more than 4 degrees on the floor, or when a bone it lays ends more than 1 cm (the ankle) or 1.5 cm (the rest) from the
stance. The refusal names the bone and the miss.

- `[loop]` and `[stance=]` are not combined: an idle that stands in the stance is its own `[loop]` clip, as `A_GuardIdle` above.
- `[stance=]` names a `pose(source=)` of this file, once. A clip, or a pose without `source=`, is refused, and so is
  `[stance=]` on a clip that is not a `clip(source=<take>)`.
- The return cannot carry `travel()`, `shift()`, `repeat=`, `[root_motion]`, physics, a holder change, a line timed by
  effort, a source retimed by `frames=` or `source_rate=`, or a plant that drives the root. Build the take without it, or leave
  the flag off. A take played part by part (`seconds=`) or turned (`aim(root, ...) [key=]`) returns as any take does: the
  return starts from where the clip ends, and the stance is the pose as written, unturned.

## Strikes that share one guard

In the game, an Animation Blueprint plays the idle and each strike is a montage on a slot. Every strike clip carries
`[stance=$Guard]`, so each ends exactly on the idle's pose and the montage blends out without a jump; each starts on it by one of the ways below.

1. Build the idle (`A_GuardIdle [loop]`) and each strike (`[stance=$Guard]`) as above.
2. In the Animation Blueprint, the idle's looping sequence player feeds a `Slot` node (`DefaultSlot`) whose result goes to the root:
   `kind:animation_blueprint`, `animgraph { n1 = AnimGraphNode_Root(Result=n2.Pose)  n2 = AnimGraphNode_Slot(Source=n3.Pose)  n3 = AnimGraphNode_SequencePlayer() [Node=(Sequence=<A_GuardIdle>, bLoopAnimation=True, ...)] }`.
   Ask `gc_describe kind:"animation_blueprint"` for the full block.
3. Each strike is a montage (`kind:anim_montage`) with one segment on `DefaultSlot` and a blend in and out of 0.15 s:
   `slots { DefaultSlot { segment(Animation=<A_Punch>, AnimEndTime=<its length>) } }`. Ask `gc_describe kind:"anim_montage"` for the rest.
4. The character plays the montage on input (Play Anim Montage, slot `DefaultSlot`).

### Start a strike from the guard

A take from another video starts in its own stance. Bring it onto the guard one of two ways; pick by the strike.

| Way | Use it for | What to write |
|---|---|---|
| Plant the feet in the guard | Strikes that keep their stance: jab, cross, hook | The take's start is set on the guard's hips, and both feet stay planted on the guard's footprint the whole strike (the rear foot may turn on its ball). The body above the hips plays the take as recorded; only the legs reach. |
| Write the step-in | Moves with real footwork: lunges, switches | A short clip from `$Guard` to the built strike's first frame (`pose(source=<A_Hook>, at=frame(0))`, the clip as built, not the raw take, so the join is exact), each foot stepping across with the lift-and-land recipe ([GCMOVE.md](GCMOVE.md), "step in and plant the foot at the new spot"). The montage plays it, then the strike; both meet on the same pose. The strike starts after the step. |

Plant the feet when the take's stance is close to the guard's; step in when its feet are far from the guard's or turned across it.

## Keep a take out of the body: collision

`collision(self)` in a clip body keeps the take's parts out of the character's own body. Its forms:

- `collision(self, hull=(Face, head))`: adds one convex hull of the part `Face`'s skin, riding on the bone `head`. A face is another skeleton, so without it a hand-face pair is not measured.
- `digits=skipped` (the default): a hand's own digits, or a foot's toes, are not checked against each other. The palm, the other hand and the rest of the body still are, and collision never re-poses a digit: the arm moves and the digits ride along.
- `digits=checked`: those digits are checked against each other too, for finger work. It is build-wide, as `hull=` is.
- `pairs=(upperarm_l|spine_04 = disabled, hand_r|head = disabled)`: turns off the listed pairs of bodies, each named by its bone, as the physics asset's `collision_pairs` does. Every other pair is checked.

Collision on a video take builds in under a minute on a short punch with the fist's digits skipped; a take that holds the hands
inside each other takes much longer.

## Rules for a measured or imported take

1. **Measured motion enters as an asset, never as numbers typed into a `.gcmove`.** Never compute a place, a facing or
   a joint angle outside the tool and paste it in ([GCMOVE.md](GCMOVE.md)). Read it with a dry run or a render, and write the
   correction as a line on the take. A take is imported as a clip on the skeleton, like a motion-capture take.
2. **A take of another body carries its path and its contacts, not its angles.** Where the body is (height, pitch) and
   when and where each foot touches (as a share of leg length) carry over, and the legs are solved to reach them. A real
   cat's joint angles put on a sculpt with other proportions curled its legs and dropped its chest 7 cm. A take of the
   character itself (a video made from its own render) applies as it is.
