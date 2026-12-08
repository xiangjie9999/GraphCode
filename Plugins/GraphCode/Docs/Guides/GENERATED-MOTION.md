# Generate an animation with GraphCode Move

A prompt clip asks a motion generator you have installed for a take, puts it on your character, and lets Move's words go on top. The sections below cover text-to-motion (A), key poses with `keys=` (B) and a held thing over a take (C). What the route cannot do is listed under [Known limits](#known-limits).

**When to use this route.** Use it for a new human action when a generator is set up on your machine: the generator gives a whole body motion, you pin the moments that matter with `keys=`, and Move’s words go on top. Use the hand-posed route instead in the cases listed under [When to use the hand-posed route instead](#when-to-use-the-hand-posed-route-instead). A precise or unusual human motion the user can film is a [motion from a video](MOTION-FROM-VIDEO.md); [Choose the route](CAPABILITY-MAP.md#choose-the-route-for-a-human-or-animal-motion) says which of the three to recommend, before you start here.

## Start with a prompt

Open **Window > GraphCode Motion Generator**. Choose your generator and turn it on with **Start**. If the list is empty, set up a generator first. [Generator setup](GENERATED-MOTION-SETUP.md)

Start with one or two actions and a clear finish. For example, “A person takes two steps forward and comes to a stop.” Keep the first take short: Kimodo’s own limit is about ten seconds a clip. Put required timings or poses in the file when the words alone give you a different action or direction. [Kimodo text prompts](https://research.nvidia.com/labs/sil/projects/kimodo/docs/key_concepts/limitations.html#text-prompting) · [Kimodo model card](https://huggingface.co/nvidia/Kimodo-SOMA-RP-v1.2)

In **Generate**, enter your prompt, duration and seed. Choose a project character in the preview controls and press **Preview** for a side-by-side look on the two bodies. Press **Open** to find the imported take. To reproduce a single-take request in a move file, carry over the prompt, seed and duration. At the same rate, subtract one from the panel’s announced sample count to get `frames=`. Write the clip in the move file from the take's prompt, seed and duration.

## A. Generate the whole clip from text

Use your existing character and IK rig paths. Save the file under `Content/`. In this example the project binds a body named `Body` and writes the output to `/Game/Hero/Anims`.

```gcmove
gcmove 2 character:/Game/Hero/BP_Hero part:Body
         ik_rig:/Game/Hero/IK_Hero into:/Game/Hero/Anims fps:30
generator:kimodo
build { A_StepStop = $StepStop }

StepStop = clip(prompt='A person takes two steps forward and comes to a stop.', frames=72, seed=7) {
  collision(self)
}
```

`frames=` counts intervals. `frames=72` spans 2.4 seconds at 30 fps, so a generator at the same rate receives a request for 73 samples, including the start and end. `seed=` defaults to `1`. Change it to try another take. Use `unreal_gc_apply` at the move file’s package path with `dry_run:true` to check it, then build with `dry_run:false` and `create:true` for a new asset. The build can start the generator itself. Allow time for the model to load and for Move to fit the clip. Check the result on the animation’s trails and speed graph. [GCMOVE.md](GCMOVE.md)

Move puts the take onto the `character:` and its `part:` body automatically. Use `worn:SkeletalMesh` in the header for a MetaHuman. Move carries the motion path and contact curves, grounds the imported take’s contact feet against the character’s soles, and prepares the take with the root on the floor under the body. The following refusals identify a missing body binding, the wrong part, or a body the take cannot map to.

```text
$Clip: a prompt clip's motion is put onto the file's character, so the file needs character: and part:<its body component>
$Clip: part:<part> is not a body a generator moves (no two legs reach its floor: a face or another part); a prompt clip moves the character's body part, and a face moves by speech=
$Clip: the take does not go onto <mesh>: <character> could not be mapped into body parts: <reason>
```

Write the floor and the contact-driven plants when the clip should hold its feet on the floor. Put these profiles above `StepStop` and replace the clip’s declaration with the one below. The `z` value is your floor’s height in centimetres; use `z=0` for a floor at the origin.

```gcmove
Floor = ground(z=0)
LeftDown = profile(curve=contact.left_foot, smooth=0.12s)
RightDown = profile(curve=contact.right_foot, smooth=0.12s)

StepStop = clip(prompt='A person takes two steps forward and comes to a stop.', frames=72, seed=7) {
  plant(leg_l, on=$Floor, weight=$LeftDown)
  plant(leg_r, on=$Floor, weight=$RightDown)
  collision(self)
}
```

Use `smooth=0.12s` so each 0-or-1 contact gently loads the plant. Heel and toe curves are available separately. Check the rig’s `.gcrig` or read its bindings in `unreal_info` for the chain and contact names. Rigs name them differently: one uses `leg_l`, another `leg_L` with `contact=Sole_L`. `collision(self)` asks Move to solve self-collision through the clip. Read the build’s notes for joint limits: they name each joint of the take that leaves the rig’s ranges.

A missing contact curve refuses the build and lists the curves on the source.

```text
$Clip: $LeftDown reads the curve contact.left_foot, and the source of $Take (<Path>) has no curve of that name; it has <List>
```

## B. Give the generator poses to pass through

Words choose the action. They often lose the side, the direction and the timing. When a moment must be exact, write a pose for it and key it. A key is a `pose()` of your own file at a moment, and the generator is made to pass through it.

This example keys the moments of a punch (a sword cut is not made on this route, see [When to use the hand-posed route instead](#when-to-use-the-hand-posed-route-instead)). Each key is a pose built earlier (a still of the character, here from built clips), and `keys=` puts it at its frame. The clip header runs over two lines because the parenthesis is open.

```gcmove
gcmove 2 character:/Game/Hero/BP_Hero part:Body worn:SkeletalMesh
         ik_rig:/Game/Hero/IK_Hero into:/Game/Hero/Anims fps:30 generator:kimodo
build {
  A_Punch = $Punch
}
KGuard = pose(source=/Game/Hero/Keys/A_Guard, from=reference) { }
KWind = pose(source=/Game/Hero/Keys/A_Wind, from=reference) { }
KHit = pose(source=/Game/Hero/Keys/A_Hit, from=reference) { }
KThrough = pose(source=/Game/Hero/Keys/A_Through, from=reference) { }
KEnd = pose(source=/Game/Hero/Keys/A_End, from=reference) { }
KBack = pose(source=/Game/Hero/Keys/A_Back, from=reference) { }
KGuardAgain = pose(source=/Game/Hero/Keys/A_Guard, from=reference) { }
Punch = clip(prompt='A person throws a right punch, then holds.', frames=55, seed=2,
  keys=($KGuard=frame(0), $KWind=frame(12), $KHit=frame(19), $KThrough=frame(22), $KEnd=frame(29), $KBack=frame(41), $KGuardAgain=frame(55))) { }
```

`frames=55` is frame 0 to frame 55, so the clip has 56 poses at 30 fps. The last key is the guard again, under its own name, because each key must be one pose of the file. This example gives the body and the hand’s path. It carries no blade, and none is added to it: see [Known limits](#known-limits).

Each key must name a `pose()` in this file and specify a moment with a unit, such as `0.5s`, `frame(22)` or `75%`. Move builds that pose by itself as a still on your character, including its plant, reach and balance instructions. It fits the still onto the generator’s body and sends a whole-body key. A still that fails stops the request. So does a key whose pose starts from the clip being generated, or from another prompt clip, because its still would need that take first. This is the refusal:

```text
line <N>: $<Clip> keys=: the key $<Pose> starts from $<Clip> itself, so it would need the take to make the take; key it with a pose of its own
```

Move refuses a key outside the clip and names the key, the moment as written, and the clip’s length. The final sample is allowed. A moment with no unit, and two keys on one sample, are refused too (`'<moment>' has no unit: a key's moment is written with one, 0.75s, frame(22) or 75%`). This message identifies a key at three seconds in a clip that ends at two seconds.

```text
line <N>: $Walk keys=: $KA=3s is outside the clip, which runs 0 s to 2 s (frame(0) to frame(60) at fps:30)
```

Within the clip, Move rounds each moment to the nearest sample at the generator’s frame rate, rounding ties up. At 30 fps, `0.65s` becomes frame 20 at `0.667 s`. The build reports both times when rounding moves a key. Give each key a distinct generator sample and stay within the generator’s key limit.

A key is met at its own instant. Between keys the body drifts toward what the words say, so write a key for every moment that matters. A key every few frames holds a path closely. In the measured hand-key study, only one key every four frames kept two hands within a handle’s spacing, and the hands still missed their targets by about 5 cm. See [Known limits](#known-limits).

Move uses an imported body when the generator, model, frame rate and joint list match. If it needs to import the generator’s body, it first requests a take without keys and saves it separately under the clip’s Takes folder. Then it requests the keyed take. The dry run says when both requests would be needed. The keyless take can serve as the `before keys` comparison in the build report and can be reused on later builds.

After generation, Move fits the character copy to the authored keys, grounds its feet with the keyed samples held, and prepares its root motion for playback. Read each key’s report for the generator’s miss on its own body, when provided, and the changes Move made to the pelvis, hands and feet on your character. Read the grounding report for any remaining movement on held samples. This fit happens before the clip’s own cleanup instructions.

Move matches saved keyed takes on the request, including the frames and whole-body keys sent to the generator. An unchanged request reuses the take. When you move a key to a different generator sample, change its resulting pose, or add or remove a key, `NEW TAKE` says which change triggered the request. A changed time can still round to the same generator sample and reuse the take. The earlier take remains available if you undo the edit.

If the generator does not support keys, the build lists the inputs it accepts.

```text
$Clip: <Title> does not take key poses (it takes <list>): keys= has N
```

## C. Add a held prop to generated motion

The generator has no props. A rifle is added by Move, on a second clip that starts from the generated one: `clip(from=$Walk)`. Start with the generated walk and a built grab pose on the same rig. This example uses the last frame of `A_RifleGrab` for the arms, hands and rifle seat. The left palm reaches a frame on the handguard, and the body and the held rifle are checked together.

```gcmove
gcmove 2 character:/Game/Rifleman/BP_Rifleman part:Body
         ik_rig:/Game/Rifleman/IK_Rifleman
         into:/Game/Rifleman/Anims fps:30 generator:kimodo
build {
  A_RifleWalk = $Carry
}
Floor = ground(z=0)
LeftDown = profile(curve=contact.left_foot, smooth=0.12s)
RightDown = profile(curve=contact.right_foot, smooth=0.12s)
Walk = clip(prompt='A person walks forward.', frames=136, seed=1) {
  plant(leg_L, on=$Floor, contact=Sole_L, weight=$LeftDown)
  plant(leg_R, on=$Floor, contact=Sole_R, weight=$RightDown)
}
Gripped = pose(source=/Game/Rifleman/A_RifleGrab, from=reference) {
  swing(clavicle_l, axis=(1, 0, 0), by=0)
  swing(clavicle_r, axis=(1, 0, 0), by=0)
}
Gun = surface(part=Rifle)
PlaceL = frame(socket=$Gun.GuardL, toward=Z, up=X)
PalmL = frame(socket=palm_grip_l, at=(-0.6, -3.6, 1.6), toward=X, up=Z)
CarryP1 = clip(from=$Walk) {
  $Gripped
  reach(arm_L, from=$PalmL, to=$PlaceL)
  collision(self, $Gun)
}
```

The feet come from the take: each foot is planted on the floor at its sole while the generator’s contact curve says it is down. `from=reference` sets the arm and hand turns from the grab frame. A plain `pose(source=…)` adds those turns to the generator’s arm swing, which leaves the rifle at the thigh. The grip pose sets just the arms, hands and rifle seat, so the legs, hips and chest keep the generated movement. Inspect the grip through the whole walk and read any warning about the held object and the plants. [Hands and two-handed grips](HANDS.md)

Two hands on one handle do not stay together from words alone, even with `keys=`. The arms swing wide between keys. The reach above closes the left hand onto the handguard afterward.

## When to use the hand-posed route instead

Write the poses and timing in Move yourself (the [hand-posed human route](HUMAN-PRESET-ANIMATION.md), [GCMOVE.md](GCMOVE.md)) when any of these is true:

- No generator is set up on your machine, and you do not want to set one up.
- You want exact, stylised poses, such as a held key pose that must look like a drawing.
- **The action is a sword cut, or anything else a held blade does. Always use the hand-posed route for it.** A generated cut does not read as a slash: the wind-up, the strike and the follow-through come out weak, and turning the arm afterward so the blade leads with its edge does not fix that. Write the grip, the poses and the timing by hand ([HOLDING-A-SWORD.md](HOLDING-A-SWORD.md), [HUMAN-THROW-AND-STRIKE.md](HUMAN-THROW-AND-STRIKE.md)).
- The body is one your generator cannot map, or the file has only authored clips. Remove `generator:` from the header then.

You can also mix the two. A pose you wrote by hand can be a key of a prompt clip, as in route B.

## Known limits

- **You set the generator up yourself, on your own machine.** GraphCode does not ship it. You accept its licences, not GraphCode. Follow [the setup guide](GENERATED-MOTION-SETUP.md).
- **Words choose the action; `keys=` chooses the side, the direction and the timing.** Walk, jump, punch, kick, cut and dodge each came out as that action in the measured runs. Left and right came out swapped, and words such as “rising”, “slow” or “back and left” were lost, so write each of those as a key (route B). Another seed gives another take.
- **A key is met at its instant, and the body drifts between keys.** A whole-body key at the start does nothing for the hands later.
- **The generator has no props.** A held thing (a rifle) is added by Move on top, route C.
- **Two hands on one handle do not stay together from words alone.** No wording gave this in the measured study. Keys held the hands within a handle’s spacing only at one key every four frames, and still missed by about 5 cm. Close the hands with a Move reach afterward.
- **Not for swords.** A sword cut, or anything else a held blade does, is written on the hand-posed route. See the section above.
- **The generator’s body is not yours.** Move carries the path and the contacts onto your character and solves the angles again. Check the hands and the feet first.
- **No loop, no repeat, no travel.** A generated motion does not end where it begins, so `[loop]`, `repeat=` and `travel()` are refused on a prompt clip or on a clip that starts from one.
- **Length.** About ten seconds a clip. Chain longer motion yourself.
- **Joint ranges.** Read the build’s notes and warnings for joints outside the rig’s ranges, and look at the result.

## Read the build result

Move saves the take under `<into>/Takes/<ClipName>/A_Take_*` and its retargeted copy beside it as `<take>_<part mesh name>`. When the file has an `ik_rig:`, the copy is named `<take>_<character><rig base name>` (for example `A_Take_x_ClothedMetaHumanIKRFighterBody`), and a dry run looks it up by that name. It matches on generator, exact case-sensitive prompt, seed and length. Editing even one character in the prompt makes a different request. The model appears in the report. Cached matching takes can rebuild on a machine without a generator. Keep the final animation asset with the project so it can play without the generator.

**The elbows follow your rig's hinge.** The generator's body gives each arm's direction but not the roll about the upper arm. With an `ik_rig:`, Move rolls each upper arm about its own length by one constant angle (measured 14 to 17 degrees), fitted so the elbow bends on the hinge the rig declares. Every joint keeps its place in every frame; only the twist about the upper arm moves, and the elbow takes it back. A roll over 45 degrees is refused, and an arm whose best roll would make any frame more than 5 degrees worse is left as it was, with the reason in the build note. Without this, a rig that declares no elbow side has its elbow's side bend zeroed, which turned each forearm in and brought the fists of a punch guard from 22 to 24 cm apart down to about 14 cm. The note reads: `the left arm rolled +x degrees about upperarm_l's length, so the elbow lowerarm_l bends on <rig>'s hinge: what its stops take off the elbow over the take ... degrees (root mean square), was ...; off the upper arm ..., was ...; the frame it harms most, N, ... degrees`. An arm whose elbow would gain under 1 degree is left as it was. `gc.Move.GenElbowOnHinge 0` turns it off.

The build reports a made or reused take. The made line shows `NEW TAKE` when the request changed and an older take exists. It keeps the old take.

```text
$Clip: take made by <Title>, model <Model>, seed <Seed>, <Frames> frames at <Fps> fps, in <Seconds> s NEW TAKE (<what> changed; the take before, <OldPath>, is kept, so undoing the edit finds it) (<Path>)
$Clip: take reused, nothing asked: <Generator>, model <Model>, seed <Seed>, <Duration> s (<Path>)
```

If the build starts the generator, the made line adds ` (started for it)` after the generator title. A dry run makes no request. It says what it would ask for when a take is missing.

```text
$Clip: no take of this request under <Folder>; a build would ask <Generator> for prompt '<Prompt>', <Duration> s, seed <Seed> (a dry run asks nothing; the clip is read here with no source)
```

If the generator cannot start, open the log named in the error. If it starts and produces no take, read the returned reason. When a take and its generator are both missing, set up the generator, build on a machine that has it, or restore the saved take from the project.

```text
$Clip: <Title> did not start: <Reason> (its log: <Path>)
$Clip: <Title> made no take: <Reason>
WARNING line <N> (<AssetName>) is not built: $Clip has no take under <Folder> and no generator named '<Generator>' is installed on this machine to make one: set it up with GENERATED-MOTION-SETUP.md, or build on a machine that has it; the rest of the file builds
```

Read `WARNING played height` before approving the clip. It means the character’s playback puts a bone somewhere other than where Move solved it. The warning names the cause. Check root motion and root locking, or the named bone’s translation retargeting, on the skeleton the animation will play on. Rebuild and inspect ground contact in playback after any change. [Root travel and visible body height in a game](ANIMATION.md#root-travel-and-visible-body-height-in-a-game)

```text
WARNING played height: $Clip on '<mesh>', played in place: '<bone>' plays <distance> cm from where it was solved ...
```

### The skeleton plays some joints at their reference

In `Skeleton` translation retargeting mode, the game uses the bone’s reference translation on the playing body. Rotation can still animate. Check `retargeting {}` in your skeleton’s `.gc` file for the joints listed in `Skeleton` mode.

Move solves these joints at the reference translations they play, with an exception for the joints that carry the body and their ancestors up to the root. These include the rig’s pelvis and full-body IK solver roots. If the rig identifies the root as a carrier and both legs attach to one joint, that joint counts too. When the skeleton uses `Skeleton` mode and Move can find no carrier below the root, the build reports that this rule is off.

Here is a build warning from a test with `grip_r` in `Skeleton` mode.

```text
WARNING $Carry, line <N>: contact($Gun.Web, on=web_fold_r) is not met: seating $Gun moves 'grip_r', the joint it hangs on, 3.90 cm, and the skeleton '<skeleton>' plays that joint's translation from the body's reference (translation retargeting `Skeleton`), so Move keys none. $Gun stays where it hangs: its Web 3.90 cm from where the seat puts it, 2.95 cm from $web_fold_r (frame 0). To seat it, put the seat in the rig (the socket on 'grip_r' at the seated place, its at=), or take 'grip_r' out of `Skeleton` in the skeleton's retargeting{}.
```

For a fixed seat, place the socket at the seated position with `at=` in the rig. If the clip must translate the attachment joint, set that joint to `Animation` in the playing skeleton’s `retargeting {}`. In a retargeting patch, `reset grip_r` does the same for this joint. `Animation` is the engine default, so the exported skeleton `.gc` omits the joint’s retargeting entry after the write. Rebuild and check that the prop stays seated in playback. [Hands and two-handed grips](HANDS.md)

When the release reports key misses and cleanup changes, read the distance from the generator’s take to each requested key first. Then check the Move corrections and any remaining warnings. Inspect the body and prop trails, foot contacts and speed graph before approving the result. The build reports take identity and reuse. The per-key and cleanup reports are partial; see Known limits.

Each prompt clip takes one source. Choose `prompt=`, `from=`, `source=` or `speech=`. Write the prompt on one line, quoted. A `#` inside the quotes is plain text, not a comment. Use a `gcmove 2` header with `generator:`. The move-file path refuses `[loop]`, `repeat=` and `travel()` on generated clips or variants that inherit them. The generator has a body format and duration limit. Text can suggest a direction or a grip, and the rig still needs authored constraints to establish precise contact, finger placement and held-object motion.
