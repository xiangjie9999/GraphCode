# Make a cinematic that tells a story

A cinematic directs the audience's attention through an experience: staging, performance, camera,
cut, light and sound express one intent. Decide what changes for the audience and the characters
before choosing how to photograph it.

The GraphCode part (assets, bindings, channels, native handoffs, output, gameplay skip and recovery)
is in [CINEMATICS-GRAPHCODE.md](CINEMATICS-GRAPHCODE.md); read it before authoring. This page is the
checklist of what not to forget. Use [ASSET-QUALITY.md](ASSET-QUALITY.md) throughout; unfamiliar work
also follows [RESEARCH-AND-PLAN.md](RESEARCH-AND-PLAN.md). An internal rough animatic is useful work,
but it does not satisfy a request for a finished cinematic.

## Checklist (save the answers as a short director's packet before production)

Intent and beats
- State the audience experience: starting state, the meaningful change, ending state, viewpoint, delivery.
- Write the beats first: each is a change of attention, information, intention or pressure, with what
  the audience knows before and after. One beat can span shots; one shot can hold several beats.
- Study complete reference scenes with their sound; separate what you observe from what you guess.

Boards, animatic, view studies
- Make boards, then time them with temporary dialogue, ambience and key cues. Stills cannot show pacing.
- Where space or framing is uncertain, run a small view study with a written question and criteria;
  record the result and revise the boards before final authoring.
- Watch the whole animatic without narrating it; a fresh viewer should say what happened and what mattered.

Staging and coverage
- Block performers, props and events through the whole passage before dressing the set; draw paths and geography.
- Give every view a function: what we attend to, what changes, what is revealed or withheld, why we enter and leave now.
- Plan attention across each beat and cut: dramatic priority, contrast, cues, a deliberate transfer of focus.
- Keep geography, eye lines, screen direction and gaze targets consistent across cuts.

Camera
- Choose position and lens with the staging; hold, move or reframe only for an intended audience effect.
- Check the entire path of a move, its landing, focus and the adjacent cut.

Edit and transitions
- Cut for meaning, thought and rhythm while layout is cheap to revise.
- Decide what carries across each boundary: time, place, viewpoint, sound. Split picture and sound cues (J/L) on purpose.
- Keep handles (extra usable source time around the cut) for retiming; handles are not simulation pre-roll,
  and a source never animated there has no extra frames.
- Keep an explicit frame ledger: display rate, numbering and end convention, master-to-source mapping.
  Example at 24 fps, zero-based, exclusive ends: a shot on master `[240,336)` from source `[12,108)` is 96 frames
  (4 s), and `source = master - 240 + 12` holds only until a trim, retime, loop or rate change; recompute then.
  A key on the exclusive end adds no output frame. Name picture cut, sound entrance, focus transfer and camera
  landing separately; a picture cut does not trim sound or reset simulation.
- Handles for a dissolve: a centered 24-frame dissolve around cut frame 100 occupies `[88,112)`; A needs 12 real
  frames past its out and B 12 before its in. Different alignment changes each side's need. Extending an edit past
  valid action cannot create missing performance or simulation history.
- J and L cuts (A `[0,48)`, B `[48,96)`): B's bell starting at frame 36 is heard 12 frames (0.5 s) before B appears;
  A's last words running to frame 60 leave B's listener visible for 12 frames before they finish.
- Camera move timing: a 60 degree reveal turn in a 6 s shot might hold 1 s, move 4 s (average 15 degrees/s), then
  hold 1 s to read the landing. That average is arithmetic, not a recommended speed: also try a shorter route,
  another duration and a straight cut, then keep the version that makes the discovery work.

Performance
- Act from intention: noticing, processing, deciding, acting, responding; listening and hesitation can carry a scene.
- Check body and face together: gaze, blinks, breath, moving holds; feet on the real ground, hands on the real prop,
  changes of support, contact and release.
- Decide whether the source clip or the sequence transform owns root travel; two journeys can double the movement.
- Judge hair, clothing and effects through the movement and the cuts; revisit framing after the final performance.

Light, color, effects, sound
- Design the lighting logic and color progression early; the focal subject must read against its surroundings.
- Build an effect around the story event (anticipation, onset, peak, consequence, decay); place the action before dust or bloom.
- Make a sound map: dialogue, effort, Foley, ambience, designed effects, music, intentional silence; mark each cue
  on-screen, off-screen, spatial or subjective, and what starts and stops it.
- Carry ambience and tails through cuts on purpose. Listen to the full mix on the intended system and a secondary one;
  check sync at decisive gestures, masking, clipping and abrupt tails.

Review
- Watch at the correct speed and color transform: intent and comprehension first, then performance, continuity,
  look and sound, then technical defects. Keep notes tied to observed moments; repair the earliest cause, replay the
  changed passage and its neighbours.

## Keep a useful shot record

Use stable shot IDs so editorial changes do not rename every source.

```text
Shot ID / revision / owner:
Story function and viewpoint:
Entry state -> action/turn -> exit state:
Master cut range / source range / working handles and required pre-roll:
Camera framing, behavior, cue, landing, lens/filmback, focus targets:
Selected technique, meaningful alternative, reason and linked study/review evidence:
Performance sources; root travel, gaze, prop and contact ownership:
Lighting/FX purpose and dependencies:
Picture cut/transition range; independent dialogue/sound cue and tail ranges:
Preceding/following bridges; source-time mapping after retimes:
GraphCode assets and native handoffs:
Latest review evidence, unresolved notes and next change:
```

## Review gates before calling it finished

| Stage | Required output | Exit condition |
|---|---|---|
| Intent and references | Brief, beats, visual/sound treatment and study plan | The intended audience change and delivery are clear; each consequential unknown has a distinguishing check. |
| Story reel | Edited boards with temporary sound | The scene's meaning and progression read without the author explaining them. |
| Layout/previs | Rough 3D performance, cameras and cut | Staging, geography, coverage and timing work together; authoring dependencies are proven. |
| Production baseline | Saved director's packet with selected views, shot/transition rationale and asset/technical owners | Necessary decisions are recorded, timing reviewed and blocking unknowns resolved before dependent production work. |
| Representative finish | A difficult passage at the intended quality | Performance, physical contacts, camera, look and sound work in the real composition. |
| Sequence finish | Complete revised cut and mix | Every shot and transition is reviewed, including first/last frames and simulation history. |
| Delivery/integration | Exported film or packaged in-game sequence | Actual output, synchronization and applicable skip/replay/control recovery pass. |

For a rendered film, approve the assembled export and mix, not just selected stills. For an in-game
cinematic, also exercise entry, completion, early and late skip, repetition and return of player control.
[CINEMATICS-GRAPHCODE.md](CINEMATICS-GRAPHCODE.md) defines those technical checks;
[VALIDATION.md](VALIDATION.md) records what each kind of evidence actually proves.
