# Smile, blink and open the jaw on a MetaHuman

Use the shipped [FaceExpressions adapter](../Examples/FaceExpressions/FaceExpressions.gcrig) with
[`Expressions.gcmove`](../Examples/FaceExpressions/Expressions.gcmove). The named controls are
`smile`, `blink` and `jaw_open`; `drive(smile, by=$Smile)` writes the native facial curves.
You do not need to discover these seven curves again or add a new expression verb.

Read [GCMOVE.md](GCMOVE.md), [GCRIG.md](GCRIG.md) and the
[native MetaHuman preservation boundary](CHARACTERS.md#72-native-metahuman-assets-are-a-preservation-boundary)
before adapting the example. Ask `gc_describe kind:"rig" block:"controls"` and
`gc_describe kind:"move" block:"drive"` for the installed grammar.

## What the adapter contains

| Control | Native curves | Output at amount 1 |
|---|---|---|
| `smile` | `CTRL_expressions_mouthCornerPullL/R`, `CTRL_expressions_eyeCheekRaiseL/R` | Mouth corners 1; cheek raise 0.6 |
| `blink` | `CTRL_expressions_eyeBlinkL/R` | Both eyelids 1 |
| `jaw_open` | `CTRL_expressions_jawOpen` | Jaw 1 |

Amount 0 sets these channels to zero; amount 1 selects the adapter's authored maximum. Cheek 0.6
is the example's chosen smile strength, not a limit imposed by MetaHuman. The left and right
channels are listed explicitly. This controls-only `.gcrig` supplies mappings; it does not build
a face mesh, skeleton or IK rig. Keep the native Face mesh, DNA, RigLogic and post-process intact.

## Use it on your character

1. Copy both files to your project's `Content/FaceExpressions/`. The adapter needs no build output.
2. In `Expressions.gcmove`, replace `/Game/Characters/BP_Character` with your assembled MetaHuman
   Blueprint. Keep `part:Face`; the body's skeleton is a different target. If you choose a different
   folder, update both `controls:` and `into:` to match it.
3. Plan with `gc_apply asset_path:"/Game/FaceExpressions/Expressions" dry_run:true`. The result
   should describe 90 frame intervals at 30 fps, zero bone tracks and seven control curves.
   Then apply the same source without `dry_run` to create `A_Expressions`.
4. Play `A_Expressions` on that assembly's Face component using its native face playback setup;
   [CHARACTERS §9](CHARACTERS.md#9-flagship-recipe-metahuman-face-plus-gcmove-body-and-macro-motion)
   explains body/face ownership and synchronization. A body clip does not automatically play this
   face sequence. Inspect the face's actual post-process/RigLogic configuration if curves change
   but the face does not.
5. Inspect neutral, each blink, the smile's onset and hold, and jaw opening, then play the whole
   sequence. The sample has blink peaks at 1.5 s and 2.6 s, and holds an 80% smile from 1.8 s;
   the jaw stays at 15%. Frame-aligned blink peaks avoid losing closure between baked samples.
   Check the face from the front and below the fringe, with its brows, lashes and facial hair.

The channels and timing come from the project's existing native-tested three-second face example:
the recorded trial showed closed eyelids, raised cheeks and a held smile through RigLogic.
Retargeting the example to a different character still requires checking that character's face;
this is an expression-control example, not a claim that every face or groom binding is validated.

## Face presets by region, and a face timed by the body

Move ships face presets beside its body presets: `$Mouth(smile, frown, snarl, pucker, open)`,
`$Eyes(blink, wide, squint, press)`, `$Brows(raise, down, knit)` and `$Cheeks(raise, puff)`, each value an amount
0..1 of its native curves, `none` (not written) when left out. A part:Face file names them and their
controls in its header:

    presets:/GraphCodeMove/Presets/Human/HumanFace  controls:/GraphCodeMove/Presets/Human/HumanFace

The controls (`HumanFace.gcrig` beside the presets) give every native curve one control, so this
smile is the mouth corners only and the cheeks are `$Cheeks(raise=)`. `knit` draws the brows together
toward the nose and `press` presses the lids tight: an angry face is `$Brows(down=, knit=)` with
`$Eyes(squint=, press=)`, since brows drawn down alone read as strain. Ask `gc_describe kind:"move"
block:"header"` and `block:"drive"` for the exact grammar.

A face's keys are a `pose(steps)` of poses written `pose(from=reference)`, each driving the controls
it sets; each key takes the control over as it comes in. A key that leaves a value out keeps what the
key before it set (as in the body presets, a value not written is not asked), so a neutral key writes
its zeros: `$Mouth(snarl=0)`. Two drives of one control anywhere else in a clip are refused. Under effort timing the body's build decides
when each body key lands, so a face key typed at a frame drifts when the body's effort changes. Name
the body's built clip in the face's header, `body:/Game/.../A_Slash`, and land a key on a body pose:

    Calm = pose(from=reference) { $Mouth(snarl=0) }
    Snarl = pose(from=reference) { $Mouth(snarl=1) }
    Keys = pose(steps) { $Calm, $Snarl [lands_at=$Contact], $Calm }
    Look = clip() { $Keys }

The body's build stores when it reached each of its poses on its clip: a list timed by effort, or a
`pose(steps)` played over the clip with no clock (equal shares, `[at=]`, a cycle at its `[phase=]`).
Where it cannot know them (a list on a travel's clock, `repeat=`), the face's build says why. The face
reads them when it builds and takes the body's length, counted in its own frames: a face at a coarser
rate than the body lands within one of its own frames. Build the body first, and build the face again
after every body build: its build note names the body build it was timed against.

In the Pose tab, a part:Face file opens on the character's Face, with its preset values as sliders;
a drag puts the pose's curves on the face. A file with `body:` opens with that body clip on the same
character, and Play plays both on the face's clock.

## Point the eyes at a place

The eyes look at a place while the head moves as the body clip has it. Name the
eye joints in a group and aim it in the face clip:

    gcmove 1 character:/Game/Characters/BP_Ana part:Face
             controls:/GraphCodeMove/Presets/Human/HumanFace
             body:/Game/Characters/Ana/A_Punch
             into:/Game/Characters/Ana/Face fps:30
    build {
      A_Punch_Eyes = $Look
    }
    Opponent = point(at=(forward=300, up=160))
    Gaze = bones(FACIAL_L_Eye, FACIAL_R_Eye)
    Look = clip() {
      aim($Gaze, at=$Opponent)
    }

The eyes are turned by the face's own evaluator (RigLogic) from the eye-look curves, so the aim writes those curves and no
bone track. The build runs the face's own DNA to find which control turns each eye left, right, up and down, and how far
at full; `HumanFace.gcrig` has one control per eye and way (`eyes_look_left_l` ... `eyes_look_down_r`). At every frame it
reads the head where `body:` has it, puts the place in the head's frame and turns each eye from its own centre, so the two
eyes converge on a near place. Past an eye's range the curves stay at full, and the build note names those frames and how
far the head would have to turn. When the eyes stay near the end of their range for a quarter of the clip or more, the note
says so: the head should turn toward the place for so long a look. Without `body:` the head stands as the face's reference
pose has it.

- The place can be fixed or moving:
  - a fixed point of the character's space: `point(at=(forward=, left=, up=))`;
  - a point on another person on the stage, which follows his clip:
    `HisFace = point(bone=$Opponent.head, at=(forward=9))`, with `Opponent = surface(part=Opponent, along=...)`;
  - a point on a bone of this body, which follows `body:`: `Fist = point(bone=hand_r)`.
- `weight=` takes a number or a `$Profile` and scales the curves, from 0 (the eyes at rest) to 1 (on the place).
- The aim is a clip line, since it follows the place at every frame. Inside a pose it is refused.
- Refused: a `drive()` of an eye control in the same clip, and a speech that writes the eye curves (`face=mouth` leaves them
  out). Also refused: a group that mixes eye joints with other joints, and a clip that plays a gazing clip inside it. Write
  the aim in the clip that is built.

## Layer an expression over speech

Write the expression's `drive()` lines inside the speech clip. This makes a MetaHuman say a recorded line with a smile held
under it and a blink over it. It uses the adapter above, copied to `Content/FaceExpressions/`; the character and the sound are
yours.

```gcmove
gcmove 1 character:/Game/Characters/BP_Ana part:Face
         controls:/Game/FaceExpressions/FaceExpressions
         into:/Game/Characters/Ana/Speech fps:30
build {
  A_Hello_Smile = $Hello
}
Smile = profile(0=0, 0.03=0, 0.09=0.6, 1=0.6)
Blink = profile(0=0, 0.5=0, 0.52=1, 0.55=0, 1=0)
Hello = clip(speech=/Game/VO/S_Hello) {
  drive(smile, by=$Smile)
  drive(blink, by=$Blink)
}
```

The clip is as long as the sound, and a profile's positions are shares of that length: here the smile comes up over the first
tenth and holds at 0.6, and one blink closes at half way. **Write, build, see, change:** check with `unreal_gc_apply` and
`dry_run:true`, then build; play the clip on the Face with the sound ([speech playback](ANIMATION-HAIR-AND-CLOTH.md#speech));
watch the mouth on the sounds that close the lips (m, b, p) and the blink; then change a `by=` value or a profile position and
build again.

| Write | What it does |
|---|---|
| `drive(smile, by=$Smile)` inside `clip(speech=...)` | Layers the smile over the speech. On a curve both write, the result is `s + d(1 - s)` for a speech value `s` and a drive amount `d` |
| `by=0` | The speech exactly as solved, curve for curve |
| `by=` a value above 1, or negative | Above 1 saturates at the face's range; a negative value takes that share away from the speech's own (`s(1 + d)`) |
| `clip(source=...)` in place of `speech=` | The same layering over any clip's face curves |
| `face=mouth` on the speech | Leaves the eye curves out of the solve, so a `blink` there is an ordinary drive |

The build note lists each layered curve and how far it moved, and checks the composed face against the solve at every frame
before writing. Every curve no control names is written exactly as the solve gives it, so the lip closures stay as solved
unless a control names a `mouthLipsTogether*` curve. To close the lips harder under a smile, add a control of your own for
`CTRL_expressions_mouthLipsTogetherDL` and `CTRL_expressions_mouthLipsTogetherDR` to your adapter and drive it over the frames
of the sound; it layers by the same rule.

**Refusals**, all before anything is written:

```text
'CTRL_expressions_eyeCheekRaiseL' in $Talk comes from the clip it is made from (from=), and drive(smile) writes it too: a drive layers over a source only in the clip that has the source (its speech= or source=), where the source's own clock and checks hold. Write the drive in that clip
```

- A drive over a curve a clip inherits through `from=` is refused as above: write the drive in the clip that has `speech=`.
- A drive over a curve whose range the face does not give (a custom curve outside the face's raw controls) is refused, naming the curve.
- Two drives of one control in one clip are refused.

## Extend and combine deliberately

- To add surprise, anger or another expression, add a named control in a project-owned adapter
  using curves actually consumed by the selected Face. These three controls are the supplied
  starting set, not a complete emotion, phoneme or arbitrary-face library.
- A child adapter replaces a same-name control's whole channel list. Reuse `parent:` for shared
  controls and calibrate the child's outputs for a character instead of redefining every clip.
- A control's `curve.` name is checked against the selected Face's DNA (its raw controls, the names
  RigLogic reads). A misspelling inside that family is refused before anything is written, with
  the nearest real names, e.g. `CTRL_expressions_jawOpn` offers `CTRL_expressions_jawOpen`. Names
  outside the raw controls (neural masks, custom curves), or a part with no DNA, build with one
  note saying their spelling was not checked. The check needs the RigLogic plugin enabled.
- One control for each facial curve: two controls writing one curve are refused before anything
  is written.
- An expression layers over speech in the same clip: write the `drive()` lines inside the
  `clip(speech=...)` body (or a `clip(source=...)` body). On a curve the speech also writes, the
  expression takes its share of the room the speech leaves and the speech keeps the rest of its
  motion: with the face's range 0..1, a speech value `s` under an expression amount `d` becomes
  `s + d × (1 − s)` (and `s × (1 + d)` for a negative `d`). At `by=0` the clip is the speech
  exactly; a control's own start value is not added over a source. Every speech curve no control
  names is written exactly as solved, so a control that names no `mouthLipsTogether*` curve leaves
  the lip closures as solved; a control on the jaw moves the jaw. The build note lists each layered
  curve with how far it moved, checks the composed face against the solve at every frame before
  anything is written, and counts any sample where a layer ran out of room.
- A curve's adapter range (`curve.CTRL_expressions_eyeCheekRaiseL=(0, 0.6)`) is the expression's
  amplitude, not a limit on the speech: the speech's cheek can still reach past 0.6.
- A `drive()` over a curve a clip inherits through `from=` is refused: write it in the clip that
  speaks, where the sound's clock and checks hold. A layer needs the face's range for the curve
  (the face's DNA gives it for its raw controls); over a curve outside them it is refused.
- `face=mouth` speech leaves the eye curves out, so a blink there is an ordinary drive.
- Curve units are native values. Joint acceleration/velocity percentages describe bones, not a
  facial float curve; time these controls with profiles rather than inventing joint effort data.
- A groom artifact needs its own inspection: compare the same expression with facial hair hidden,
  then inspect the groom's binding, materials and simulated playback. A white speck alone does
  not establish that the expression curves or the groom binding are at fault.
