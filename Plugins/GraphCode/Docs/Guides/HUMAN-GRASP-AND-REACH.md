# Human movement: grasping and reaching

[Human movement guides](GCMOVE.md#what-your-clip-does-and-what-to-read-for-it) · this page: how a hand grasps and how an arm reaches.

This guide says what a hand does when it takes hold of something, and what an arm does on the way there. It gives the
numbers a result can be checked against. How a grip is built and fitted in GraphCode is [HANDS.md](HANDS.md) and
[POSES.md](POSES.md); this guide points into them and does not repeat them.

**What the numbers are.** Each row names its source and what was read. *Table* means the value came from a table in the
full text. *Abstract* means only the abstract was read. *Secondary* means a page quoted another author. *Derived* means
arithmetic on cited rows, and the arithmetic is shown. Populations are given where the source gives them. Values from
one lab or a few people are examples, not norms. Copy a whole consistent set from one row. Never mix extremes from
different rows into one pose.

## What a correct-looking result is

- **A reach** opens the hand as it travels. The hand is widest in the second half of the reach, then closes on the
  object. At its widest it is about 4 cm wider than the object (Furmanek 2019), not exactly as wide as it.
- **The hand slows for longer than it speeds up.** About two thirds of the reach is slowing down.
- **A grip fits the object.** A thin cylinder bends the fingers a lot. A wide one bends them a little. The outer
  finger joint (DIP) bends less than the middle joint (PIP): far less on a thin cylinder (ratio 0.58 at 10 mm), nearly
  as much on a wide one (0.88 at 120 mm).
- **The wrist is bent back (extended) when a hand grips.** A grip with the wrist dead straight looks stiff.
- **A far reach brings the trunk in.** The trunk leans and turns when the arm alone cannot get there.

## The movement, in order

### A reach-to-grasp

Times are shares of the whole reach ("movement time"). The sources disagree a little on each, so ranges are shown.

| Event | When | Source |
|---|---|---|
| Hand starts to move | 0% | |
| Peak hand speed | **31.5-34.0%** of movement time (table cell 32.0 ± 5.4%). So about 2/3 of the reach is slowing down | Furmanek et al. 2019 (table), n = 13 |
| Peak hand speed, review statement | In the first half of the movement | Broome et al. 2019 |
| Maximum grip aperture (MGA, the widest the thumb and index finger get) | **64.4-69.0%** of movement time (table cell 66.4 ± 6.2%) | Furmanek 2019 (table) |
| MGA, review | Intercept at **60%** of movement time, rising **1.8% per cm** of object size (32 experiments). Always in the second half, and later for larger objects | Smeets & Brenner 1999 |
| MGA, grasp lasting 400 ms or 800 ms | **61%** at 400 ms, **75%** at 800 ms (self-paced). Jeannerod 1984 put self-paced MGA at about 75% | Heath et al. 2012, n = 15 (11 M), aged 20-28, objects 20-50 mm |
| Peak opening, then peak deceleration | Both in the second half | Broome et al. 2019 |
| The grip closes | The digits curve strongly near the object. Each digit approaches its contact point roughly perpendicular to the surface | Smeets & Brenner 1999 |
| Whole reach-to-grasp, 24-36 cm | **904-1122 ms** (table cell 904.3 ± 95.0) | Furmanek 2019 (table), n = 13 |

At 30 frames a second, 0.904-1.122 s is about 27-34 frames (*derived*: frames = seconds x fps, as in
[ANIMATION.md](ANIMATION.md#compose-movement-in-stages)).

Speed and vision change the picture:

- Less vision (peripheral vision, eyes closed, touch only) gives a larger, earlier MGA and usually a longer movement
  (Smeets & Brenner 1999, review of 4 studies).
- Moving as fast as possible gives a **15% larger MGA** (Wing 1986, quoted by Smeets & Brenner 1999).
- The grip prepares about **150 ms before** an expected impact (Johansson & Westling 1988, abstract).

### The hand path and speed

| Value | Source |
|---|---|
| The hand path is roughly straight with a bell-shaped speed profile | Abend, Bizzi & Morasso 1982 (abstract) |
| A single-peaked tangential speed curve | Morasso 1981 (abstract) |
| Point-to-point paths are about straight. Speed drops where the path bends sharply | Flash & Hogan 1985 (abstract) |
| Minimum jerk: x(t) = xi + (xf - xi)(10(t/d)^3 - 15(t/d)^4 + 6(t/d)^5). Peak speed is 1.875 for unit distance and unit time, at t = 0.5, in general **1.875 x D/T at the midpoint** | Duarte, BMC notebook (Hogan & Flash 1984, 1985) |
| **Animator caution.** A real reach-to-grasp peaks at about **32%** of its duration, not the **50%** that minimum jerk predicts. Use a skewed profile with a long final slowdown | *Derived* from the Furmanek peak-speed row and the minimum-jerk row |

### Finger order in a power grip

| Value | Source |
|---|---|
| MCP or PIP starts first. The DIP is always last to move. The DIP only fully flexes after the MCP has | Gülke et al. 2013 (abstract), n = 48, sensor glove |
| As the cylinder gets thinner, MCP and PIP flexion rises while the DIP angle stays constant | Lee & Rim 1991 (abstract), n = 4, 5 cylinders |
| At 10 mm the PIP bends most: its angle in each finger was significantly larger than the other joints' | Shimawaki et al. 2019 |

## Angles and distances

### Grasp types

| Item | What the hand does | Source |
|---|---|---|
| Power grip | The object is clamped between the flexed fingers and the palm. The thumb lies roughly in the plane of the palm and pushes back | Napier 1956 (abstract) |
| Precision grip | The object is pinched between the finger pads and the opposing thumb pad | Napier 1956 (abstract) |
| Pad opposition | Force runs parallel to the palm, pad against pad (a needle, a small ball). The thumb is virtual finger 1 | Feix et al. 2016 |
| Palm opposition | Force runs perpendicular to the palm (a large hammer, a screwdriver). The palm is virtual finger 1 | Feix 2016 |
| Side opposition | Force runs across the palm: a key held between the thumb pad and the side of the index finger, or a cigarette between two fingers | Feix 2016 |
| Thumb abducted or adducted | Abducted: the thumb can oppose the fingertips. Adducted: it presses the side of the fingers or is out of the way | Feix 2016 |
| Lateral (key) pinch | Thumb pad on the side of the index finger. Keys, small knobs, flat objects, cords. Strong, mostly short holds | Bullock et al. 2013 |
| Tripod | Thumb, index and middle pads. Small knobs, screws, drill bits. Short holds | Bullock 2013 |
| Lateral tripod | Pens, end mills, hex keys | Bullock 2013 |
| Pulp pinch | Object between the thumb and the index and/or middle finger | Feix 2016, quoting its ref. 39 |
| Taxonomy size | 33 grasp types, which reduce to 17 if object shape and size are ignored | Feix 2016 |
| Grasp numbers confirmed in the Feix text | #1 large diameter, #2 small diameter, #3 medium wrap, #6 prismatic 4 finger, #9 palmar pinch, #11 power sphere, #12 precision disk, #14 tripod, #16 lateral, #17 index finger extension, #19 distal type, #20 writing tripod, #21 tripod variation, #22 parallel extension, #23 adduction grip, #24 tip pinch | Feix 2016 |
| Hook grasp | Left out of the taxonomy because it depends on gravity | Feix 2016 |

### Finger joint angles in a cylinder grip

Shimawaki et al. 2019, from a CT bone model. Population: 10 Japanese men aged 21-25 with no hand injury or disease.
Power grip, the thumb opposing the fingers. Flexion is the angle between the long axes of adjacent bones. Zero is taken
to be full extension (implied, not stated outright). The thumb was not measured. Mean flexion in degrees, SD in
brackets.

| Cylinder | Joint | Index | Middle | Ring | Little |
|---|---|---|---|---|---|
| 10 mm | MCP | 65.6 (7.9) | 75.9 (5.5) | 76.6 (14.9) | 64.1 (12.1) |
| 10 mm | PIP | 105.5 (9.2) | 104.8 (9.8) | 110.5 (6.1) | 93.0 (13.3) |
| 10 mm | DIP | 48.2 (22.7) | 64.8 (16.4) | 57.2 (16.8) | 65.8 (8.9) |
| 60 mm | MCP | 39.7 (11.8) | 46.3 (15.4) | 38.7 (12.5) | 35.2 (15.9) |
| 60 mm | PIP | 48.0 (7.7) | 48.1 (8.1) | 48.7 (6.8) | 32.8 (11.3) |
| 60 mm | DIP | 35.2 (6.8) | 34.5 (7.5) | 27.1 (7.1) | 30.0 (9.6) |
| 120 mm | MCP | 32.2 (5.5) | 22.9 (10.3) | 15.1 (8.5) | 12.6 (5.7) |
| 120 mm | PIP | 24.2 (6.5) | 25.9 (6.7) | 24.7 (9.1) | 15.2 (5.2) |
| 120 mm | DIP | 18.9 (6.1) | 20.0 (12.0) | 16.1 (6.4) | 11.9 (5.3) |

DIP/PIP coupling ratio across all fingers: **0.58 at 10 mm, 0.80 at 60 mm, 0.88 at 120 mm** (Shimawaki 2019).

One more set, a different method and sample:

| Value | Population | Source |
|---|---|---|
| Mean flexion: PIP 43°, MCP 28°, DIP 26° (unclear whether per cylinder size or averaged over all sizes) | n = 48 (11 F, 37 M), 5 cylinder sizes, sensor glove | Gülke et al. 2010 (abstract) |

**Where the sources disagree.** Lee & Rim 1991 found the DIP angle constant as the cylinder got thinner. Shimawaki
2019 found it falling from 48° to 19° (index finger) as the cylinder widened from 10 to 120 mm. Both are shown. Do not
average them.

### How wide the hand opens

MGA is the maximum thumb-to-index distance. MGA = maximum grip aperture.

| Value | Population and convention | Source |
|---|---|---|
| MGA grows with object size at a slope of **0.82** (mean of 35 published experiments). The model predicts 0.81 | Review of experiments | Smeets & Brenner 1999 |
| Objects **7.2 / 5.4 / 3.6 cm** give MGA of about **11.1 / 9.5 / 7.8 cm** | n = 13 (2 F), 23.9 ± 6.8 y, reaches of 24, 30 and 36 cm, real objects | Furmanek 2019 (table 2) |
| From those numbers MGA is about **3.9-4.2 cm larger** than the object, with a slope of about **0.92** | *Derived* from the 30 cm values of the row above | |
| MGA is always a little larger than the object, and comes later for larger objects | n = 12 young (mean 27.7 y), cylinders 5, 7 and 9 cm | Holt et al. 2013 |
| Most grasps are used on objects under 500 g, and most need a hand opening of 5 cm or less | Grasp survey | Feix 2016 |

**Where the sources disagree.** The slope is 0.82 (35 experiments) against about 0.92 (Furmanek). The excess over the
object is "slightly larger" in Holt but about 4 cm in Furmanek. The size depends on marker placement. When MGA happens
is 60% plus 1.8% per cm (review), 64-69% (Furmanek), or 61% for 400 ms against 75% for 800 ms (Heath). Speed effects
also disagree: Wing 1986 found faster movements gave a later MGA, while Wallace & Weeks and Heath found earlier.

### How often each grasp is used

Bullock et al. 2013: 2 housekeepers and 2 machinists, 7.45 h of video each.

| Value | Source |
|---|---|
| 80% of grasping time: housekeepers used 5 grasp types, machinists 10 | Bullock 2013 |
| Medium wrap is 23% and precision disk 17% of grasp duration. Precision disk is inflated by towel wiping | Bullock 2013 |
| Overall mix: 40.0% power, 22.4% intermediate, 37.6% precision | Bullock 2013 |
| The top 10 grasps cover 81% of duration and 72% of frequency | Bullock 2013 |

Feix 2016, Table I (the same data), frequency % / duration %:

| Grasp | Frequency % | Duration % |
|---|---|---|
| #3 medium wrap | 12.7 | 23.8 |
| #16 lateral | 8.9 | 5.9 |
| #14 tripod | 8.4 | 6.1 |
| #12 precision disk | 7.1 | 18.8 |
| #11 power sphere | 6.3 | 4.8 |
| #17 index finger extension | 3.4 | 5.6 |
| #25 | 10.4 | 5.1 |
| #8 | 6.4 | 4.3 |

The names of #25 and #8 are not on any page that was read. Feix 2016 also reports that the 17-grasp reduced set covers
83.4% of duration and 75.8% of frequency. Bullock gives 23% and 17% for medium wrap and precision disk, and Feix gives
23.8% and 18.8% for #3 and #12. The difference is not explained.

### The wrist in a power grip

Degrees from neutral.

| Value | Population | Source |
|---|---|---|
| Self-chosen wrist posture during grip: **35° extension and 7° ulnar deviation** | Part 1 n = 20, Part 2 n = 21, healthy, Jamar dynamometer | O'Driscoll et al. 1992 (abstract) |
| At least **25° of extension** is needed for full grip strength | same | O'Driscoll 1992 (abstract) |
| At 15° extension, or with no radial/ulnar deviation, strength falls to 2/3-3/4 of normal | same | O'Driscoll 1992 (abstract) |
| The wider the grip span, the less the wrist extends (linear) | same | O'Driscoll 1992 (abstract) |
| Strongest grip at **15° extension and 0° deviation** (9 postures tested) | Pryce (year not given) | Li, Univ. Pittsburgh MSRC abstract, citing Pryce (secondary) |
| Wrist range used across 24 daily tasks: **54° flexion to 60° extension, 40° ulnar to 17° radial** | Probably Ryu 1991 (the page spells it "Rye") | same Li abstract (secondary) |

**Where the sources disagree.** O'Driscoll: self-chosen 35° extension and 7° ulnar, with strength dropping at 15°
extension. Pryce (through Li): strongest grip at 15° extension and 0° deviation. Both are shown.

### Grip force and load force

| Value | Source |
|---|---|
| Grip force rises in step with load force, keeping a small safety margin above slipping | Johansson & Westling 1984 (abstract) |
| Grip correction after a slip: **74 ± 9 ms** | Johansson & Westling 1987 (abstract) |
| Reflex response latency: **60-80 ms** | Johansson & Westling 1987 (abstract) |

### How far a person can reach

Distances and conventions are as each row states.

| Value | Population and convention | Source |
|---|---|---|
| Forward grip reach, US adults 19-65. Men **725 / 785 / 845 mm**. Women **655 / 710 / 765 mm** (5th / 50th / 95th) | Arm horizontal at shoulder height, measured from the back of the shoulder blades to the grip axis. The table's own source is not named; it looks like Pheasant's *Bodyspace* | CityU "Online Anthropometry" pp. 34-36 |
| British, same measure. Men 720 / 780 / 835. Women 650 / 705 / 755. Japanese men 630 / 690 / 750, women 570 / 620 / 670. Hong Kong men 640 / 705 / 770, women 580 / 635 / 690 (mm) | same | CityU (table) |
| Fingertip reach = grip reach + **60%** of hand length. Thumb-tip reach = grip reach + **20%** of hand length | same | CityU |
| Index fingertip reach, shoulders against a wall. Men **81.1 / 88.0 / 96.0 cm**. Women **73.6 / 79.8 / 86.9 cm** (percentile labels not given in the note) | FAA Technical Operations staff, n = 1,244, clothed; wall to index fingertip | FAA HFDS Appendix B |
| Same, with the shoulder pushed forward. Men **87.0 / 94.8 / 104.3 cm**. Women **78.0 / 86.6 / 94.2 cm** | same | FAA HFDS Appendix B |
| Forward functional reach including body depth at the shoulder. Men 50th **32.5 ± 1.9 in**. Women **29.2 ± 1.5 in**. Mixed 50/50 population **27.2 / 30.7 / 35.0 in** (percentile labels not given in the note) | NASA 1978 *Anthropometric Source Book* (RP-1024), via a DoD guideline. Units are inches | DENIX "Anthropometric Guidelines" |
| Shoulder (acromion) to functional pinch: men **26.9 ± 1.7 in**, women **24.6 ± 1.3 in**. Mixed **22.6 / 25.6 / 29.3 in** | same | DENIX |
| Farley's work areas: normal = forearm swung about a stationary elbow. Maximum = straight arm swung about the shoulder | Spanish workforce model | INSST NTP 1088 |
| Squires 1956: the elbow is not fixed but moves on an arc of radius **17.78 cm**. Upper-arm external rotation is capped at **65°** | r = 17.78 cm, alpha = 65° (as summarised by the tool that read it) | INSST NTP 1088 |
| Conventional models overestimate the normal work area by **26%** on average | 5th-percentile female, 95th-percentile male | Wang, Das & Sengupta 1999 (abstract) |

### The trunk joins the reach

| Value | Population | Source |
|---|---|---|
| The trunk joins in mainly when arm plus shoulder-blade motion cannot reach the target. It starts with the arm and keeps moving until contact. Trunk flexion finishes last | n = 6, 5 targets (2 within arm's length, 3 beyond) | Kaminski, Bock & Gentile 1995 (abstract) |
| When the trunk movement is instructed, it starts about **175 ms before** the hand and ends about **200 ms after** it | Fast planar reaches with forward or backward trunk motion | Ma & Feldman 1995 (abstract) |
| Hand and trunk usually start together. The trunk adds to hand travel only after peak hand speed | Seated pointing | Rossi, Mitnitski & Feldman 2002 (abstract) |
| Seated reaches at 60%, 100% and 140% of arm length. The legs actively bear body weight at 140% | n = 6 | Dean, Shepherd & Adams 1999 (abstract) |
| The trunk supplies **11%** of reach length unloaded and **27.5%** with a hand load. Loaded: trunk flexion **5 ± 5°**, rotation **17 ± 6°** | n = 26 (12 M), 21 ± 3 y | Faity et al. 2021 |

**Where the sources disagree.** The trunk starts about 175 ms early when the trunk movement is instructed (Ma &
Feldman) but at the same time as the hand in natural reaches (Kaminski, Rossi). It adds hand travel only after peak
hand speed (Rossi).

## The most common mistakes

Read from the rows above.

1. **The same finger angles whatever the object.** The index PIP goes from 105.5° on a 10 mm cylinder to 24.2° on a
   120 mm one. A fixed fist angle is wrong for both.
2. **A hand opened exactly to the object's width.** The widest opening is a few centimetres larger than the object
   (about 3.9-4.2 cm in Furmanek 2019).
3. **The hand widest at the start or at contact.** The widest opening comes in the second half, at about 60-69% of the
   reach in the studies that measured it (75% in a slow one), and later for larger objects.
4. **A symmetrical, minimum-jerk speed curve.** A real reach peaks at about 32% of its duration and then slows for the
   rest. Use a skewed profile with a long final slowdown.
5. **The fingertip joint closing first.** The knuckle (MCP) or the middle joint (PIP) starts first. The DIP moves last.
6. **A dead-straight wrist while gripping.** People grip with the wrist extended: 35° in one study, with grip strength
   falling at 15° of extension; 15° gave the strongest grip in another. Do not hold the wrist at 0° and call it a grip.

## How to author it in GraphCode

[HANDS.md](HANDS.md) and [POSES.md](POSES.md) own the mechanics. This is only what to take from the tables.

| You want | Where it is built | What the numbers do |
|---|---|---|
| A fist | [HANDS.md Step 3](HANDS.md#step-3-make-a-fist), [POSES.md](POSES.md#close-a-hand-grips-and-fists-that-look-right) | Check the stopped finger angles against the cylinder table. A fist is a very thin cylinder |
| A hand closed on a handle | [HANDS.md Step 5](HANDS.md#step-5-hold-a-handle-a-sword-a-hammer) | The handle's thickness decides the angles. Ask each joint for nearly its limit and let the prop stop it, then compare the stopped angles with the table |
| Fingers close in a real order | `MCP = bones(index_01_r, ...)`, `PIP`, `DIP` as in HANDS Step 3 | Knuckle first, then middle joint, then tip. A collision pose does this by itself ([POSES.md](POSES.md)) |
| The thumb | HANDS Step 3 and Step 7: out, roll, curl, across | The notes give no thumb angles in a cylinder grip. See "What is not known yet" |
| A pinch (pad to pad) | No recipe in the guides | The nearest tools are `contact(...)` with a thumb pad on the fingers and `reach(index_r, contact=IndexPad, ...)`. Nobody has built a pinch recipe here |
| An arm reach | `reach(arm_r_limb, to=$Point)` ([ANIMATION.md](ANIMATION.md#what-each-implemented-instruction-does)); a reach on a whole body roots the arm chain at the upper arm ([HANDS.md Step 2](HANDS.md#step-2-rig-the-hand-gcrig)) | Check the target's distance against the reach table. The reach note says how many cm short it ended. A far place or a cut: `[share=]` on the reach brings the trunk and hips ([The body joins a reach](#the-body-joins-a-reach)) |
| The hand opening as it travels | `swing` on the finger bones with a `profile` | Peak opening at about 60-69% of the reach, about 4 cm wider than the object |
| A reach's speed shape | The timing of your key poses (below), not the reach's `weight=` | A weight ramp from the start hands the whole journey to IK; see "Key poses carry the arm" |

Convert a reach time to frames: frames = seconds x fps. A 1 s reach at `fps:30` is 30 frames.

### Key poses carry the arm; IK lands the last few centimetres

This is how an animator builds a reach, and it is the way to build one here. **Contact is the last mile, never the
route.** If a reach's `weight=` rises from 0 at the start of the clip, the IK solver picks the whole path from the
hanging arm to the object: it tucks the elbow in against the body, and on the way the forearm sweeps across the belly or
through the shirt. Nothing you wrote said that, and no setting fixes it. Raising a collision `gives=` only lets the
solver tuck the arm in further.

1. **Pick the beats** from the table above: the start, the peak speed (about a third of the way), the widest hand
   opening (about two thirds), the approach just short of the object, and contact.
2. **Solve each contact pose once, on its own.** Build it in a keys `.gcmove` with the reach at full weight from its
   first frame (`weight=` a profile that is 1 throughout), the arm already at the object, the fingers closing on it.
   Author where the elbow goes with the arm's own swings beside the reach (for a cup close in front of the belly, the
   elbow out to the side, as a person lifts it). Render the pose and read its notes before anything uses it.
3. **Block the travel in a timeline.** Read each key pose with `pose(source=)` and enter it with `from=reference` at its
   beat, so the arm moves between keys in joint space, on the path you chose. Add in-between keys where the path needs
   them: if the forearm passes close to the body, a key with the elbow out keeps it clear.
4. **Let the reach land only the contact.** Its `weight=` stays 0 through the travel and rises to 1 over the last few
   frames before contact, so the solver corrects centimetres, not the route.
5. **Check the whole motion, not the end pose.** A refusal mid-travel is a path you authored too close; fix the key,
   not a tolerance.

**Where a place stands.** A place with no `bone=` is in the character's own frame, its absolute front, measured from the origin between the feet: it does not turn with the chest. `Target = point(at=(forward=95, up=150))` stays at 95 cm ahead and 150 cm up while the trunk turns, so it is the place for something in the room (an opponent, a bag, a shelf). A place with `bone=` rides that bone and carries its offset with it: `Glove = point(bone=head, at=(forward=10, down=10))` is a glove at the chin, wherever the head goes. `relative=character` measures from where the bone stands at rest and rides nothing. `gc_describe kind:"move" block:"places"` has the rest.

**The same reach in several keys is one hold.** Write `reach(arm_l_limb, to=$GloveL)` in every key where the hand stays at the chin: reaches on one chain with the same `from=`, place, facing and contact are ONE hold, weighing the larger of their weights at each frame, and the build says so (`so the two are one hold`). A reach with another goal on the same chain is still refused (`a chain has one goal`). To solve a contact reach into one pose and leave it out of the clip's live list, write `[key]` on it inside that pose ([GCMOVE.md](GCMOVE.md#put-each-fact-where-it-holds)).

**A pose that places a HELD thing** (where a sword, a tool or a gun ends a motion) is solved the same way, with the
thing as the target: `reach(chain, from=$Grip, to=$Place)` puts its grip there and `aim(chain, from=$Axis, at=$Point)`
points its length (a `frame()` on the hand's grip socket, `toward=` the part's long axis); the wrist then follows from
the aim instead of from angles you guessed. The chain must end at a bone that carries the bone the thing rides: on a
MetaHuman, `arm_r` ends at `middle_metacarpal_r`, which does not carry `palm_r`, so declare one ending at `hand_r` in
the character's `.gcrig`, never at the unlimited carrier itself
([HUMAN-THROW-AND-STRIKE.md](HUMAN-THROW-AND-STRIKE.md#a-cut-with-a-held-blade)).

### Tune a key pose in seconds, not minutes

Tune the arm of a contact pose as a **one-frame clip**, before any fingers close:

```gcmove
ArmKey = clip(frames=1) {
  swing(upperarm_r, axis=fold, by=30)      # the arm you are tuning
  swing(upperarm_r, axis=side, by=-30)
  swing(lowerarm_r, axis=fold, by=60)
  reach(limb_r, from=$Palm, to=$Grasp, weight=$Held)
}
```

Dry-run it with `gc_apply` (`dry_run:true`). On a clothed MetaHuman with `worn:` this took about 14 s a round. The same key as a 30-frame clip with the fingers closing under `collision=` took about 3.5 minutes: the
collision fit runs over every frame. So change one or two numbers a round on the one-frame arm, and add the fingers only
once the palm lands where you want it.

**Find the place before you dry-run it: the bubble.** `gc_render` draws every place the arm can hold on the key's source pose
(bright: every joint in range; the body and the key's build are tried on the points you ask); the call is in
[HUMAN-THROW-AND-STRIKE.md](HUMAN-THROW-AND-STRIKE.md#a-cut-with-a-held-blade), step 2 (leave out `aim:` and the blade bone when the
hand holds nothing). Give it `key:"<your .gcmove's path>:<the key's clip>"`: the trunk then turns and the hips rise or sink as that
key's build does, and asking a point builds that key with this arm's reach moved there, nothing saved. Its `build` answer is the
build's own ("accepted", or why not) and the one to trust: the build's balance moves the shoulder after the picture is drawn. A
two-handed key works too: the bubble's arm takes its own reach, and the other hand stays where the key puts it.

**The place is the bubble's MAX EXTENSION, every time.** Ask toward the target with no `distance` and write the max line it answers: `point(at=...)` for an empty hand,
reached with the hand itself (`reach(arm3_l, to=$Place)`), the hand as the forearm carries it there. Do not pull the place a few
centimetres inside the max to bend the elbow, and do not add a palm facing (`toward=`) the bubble did not test: a wall switch
placed 13 cm inside its max with the palm turned to the wall by hand built with the wrist bent back 50 deg and the forearm twisted to
its stop, and the hand looked awkward.

Read the build's notes each round and fix the largest problem first:

| The note says | What it means | What to change |
|---|---|---|
| "its joints asked N degrees past their ranges (... wrist N)" | The hand cannot face the target from this arm | Turn the forearm in the arm pose, or take the object from another side (a round cup can be held anywhere round it) |
| "could not be put where the file asked - N cm short ... Which way: ... sideways" | The arm cannot reach that point in that plane | Move the elbow out or in, lean the trunk toward the object, or step closer |
| "could not establish incoming body-clearance baseline: 'A' intersects 'B'" | Your own arm pose is already inside the body | Fix the arm pose: it is your path, not the reach |
| "maximum orientation residual N degrees" | The palm lands turned away by that much | As for the wrist row |

Render the key from the front and the side before a timeline uses it ([HANDS.md](HANDS.md#check-it)).

**The wrist.** The guides do not map a wrist control. On the hand rig in HANDS.md the wrist bone is rigid. On a body
rig, probe the wrist's axis and sign with a two-frame clip and a render, the way
[WALK-AND-RUN.md](WALK-AND-RUN.md#2-draw-the-legs-in-place) tests the shoulder, before you write an extension angle.

**The trunk.** A reach with `[share=]` brings the trunk, and the hips for a far place, itself: see [The body joins a reach](#the-body-joins-a-reach) below. Without a share the reach moves its arm chain only, and the spine bones are yours: swing them with
`axis=fold` and `axis=twist` as an override, or for a lean you want to keep, and read the reach note to see whether the arm
still ends short.

**Look at the result.** Close-ups from the palm side, the back of the hand and the far side of the object
([HANDS.md](HANDS.md#check-it)). A grip that passes every check can still look wrong.

### The body joins a reach

**Touch a point beyond the arm's span.** In the touch pose, write the reach `[share=1, key]` and name the trunk
in `support=`. Keep both plants and balance on the clip. Check the reach fact for the touch pose first, then check
the travel and balance. This standing example's isolated `Touch` key reaches its fingertip mark within 0.000 cm at
the build's displayed precision.

```gcmove
gcmove 1 character:/Game/GraphCodeExamples/MetaHumanStrike_20261025/BP_StrikeStage part:Body worn:SkeletalMesh
         ik_rig:/Game/GraphCodeExamples/Fight_20261124/IKR_FighterBody
         controls:/Game/GraphCodeExamples/Fight_20261124/FighterBody
         physics_asset:/Game/GraphCodeExamples/MetaHumanBody_20261009/PHAT_ClothedReferenceBody
         presets:(/GraphCodeMove/Presets/Human/HumanBody,/Game/GraphCodeExamples/Fight_20261124/HumanFight)
         into:/Game/Animations/Examples/StandingReach fps:30
build {
  A_Touch = $ReachClip
}
PracticeFloor = ground(z=0.85)
Spot = point(bone=upperarm_r, at=(forward=110%, down=75%), of=arm_r_limb, in=$AtSpot)
Fingertip = point(bone=middle_03_r)
Trunk = bones(spine_01, spine_02, spine_03, spine_04, spine_05)
OverFeet = point(at=(forward=9))

Ease = pose(from=reference) {
  $Stance(knees=12)
}
Touch = pose(from=reference) {
  $Stance(knees=18)
  $Head(look_at=$Spot)
  reach(arm_r_limb, from=$Fingertip, to=$Spot, support=$Trunk) [share=1, key]
}
Keys = pose(steps) { $Ease, AtSpot: $Touch }
ReachClip = clip(frames=30) {
  $Keys [accel=(80%)]
  plant(leg_l, on=$PracticeFloor)
  plant(leg_r, on=$PracticeFloor)
  balance(pelvis, over=(leg_l, leg_r), at=$OverFeet, max=24, lower=10)
}
```

The worked key: where the blade ends and points, `[share=]`, the plants, `balance`, the gaze. The example uses the sword rig’s declared leg limbs and its named ball contacts.

```gcmove
Trunk = bones(spine_01, spine_02, spine_03, spine_04, spine_05)   # the bones the share turns
CutLoad = frame(at=(up=149, forward=43, right=39), toward=(up, back=30))   # where the blade ends, which way it points
C0 = clip(source=/Game/MySlash/A_Guard, frames=1) {
  reach(sword3_r, from=$Blade, to=$CutLoad, support=$Trunk) [share=0.4]    # the intent; the share is how much the body joins
  plant(leg_r, contact=Ball_R, on=$Floor)  plant(leg_l, contact=Ball_L, on=$Floor)    # the feet stay
  balance(pelvis, over=(leg_r, leg_l), max=35)        # the weight stays over them
  aim(neck, from=$Face, at=$Opponent)                     # the gaze
  collision(self, $Sword)
}
```

**`support=` names the bones the share turns.** Use a `bones()` group (`support=$Trunk`) or a list of bones. The bone names above are the MetaHuman's. Use your rig's names on another body.

What the share (`0 < s <= 1`) does; the build's notes say each step:
- **The trunk turns toward the place by the share**: from the first bone above the planted legs' hips up to the chest
  (`spine_01` to `spine_05` on a MetaHuman), each joint by the room it has. A place above the chest opens the chest upright
  toward it (a turn, not a tilt); for a place below, the trunk keeps its coil and takes the least turn onto it, which
  inclines it toward a low place.
- **A place that rides the pelvis or a leg is turned toward by the same rule as a place fixed in the room.** The hand's place goes with the bone, and the trunk takes the share's turn toward where the place is in each pose. A place the trunk itself carries (on a spine bone or what hangs from it), a socket's place, a place riding a prop, and a reach that goes OUT a way keep the behaviour they had.
- **The pelvis is not turned by it** when planted legs hang from it (note: `'pelvis' carries planted legs`): the hips are the
  plants' and balance's. No word turns the hips with the reach yet; that stays your line (the hand route in
  [HUMAN-THROW-AND-STRIKE.md](HUMAN-THROW-AND-STRIKE.md#a-cut-with-a-held-blade)).
- **The hips rise or sink for a place past the limb's reach.** With a `balance` line in the clip, a place beyond 0.95 of the
  limb's span moves the hips straight up or down by the excess, the planted legs re-solving with the feet staying; it stops
  at `balance(max=)` and where a leg would pass 0.97 of its span. For an authored lean, solve the contact with the trunk
  in the touch key as above and read the final fingertip and support results.
- **The build does not place the free arm.** A reach with `[share=]` says `the other hand is not placed by the build`; give the free arm a line of its own in the key, after the working reach: `reach(arm_l_limb, to=$FreeHand)` to a point you declare. A written `reach`, `aim` or other constraint line on the free arm's chain is yours alone.
- **The edge is the arm's when `up=` is omitted.** A body-words `frame(toward=...)` with no `up=`, reached with `from=`, asks
  only where the blade points; its edge is the line from the shoulder to the place made square to the blade, then turned to
  the forearm the solve built (up to 8 passes). Keys each solved alone can still come far apart (85 degrees in the swing
  check), so for a swing name the edge at both keys ([the swing's keys](HUMAN-THROW-AND-STRIKE.md#a-cut-with-a-held-blade)).
- **Cautions.** A share cannot make a push lean and can undo a lean you wrote ([HUMAN-LIFT-CARRY-PUSH.md](HUMAN-LIFT-CARRY-PUSH.md)). A written pelvis, chest, thigh, knee, heel, free-arm or edge line is the plan's OVERRIDE (or your style):
  read the notes for how it combined with the share; the guides do not show every combination.

## What is not known yet

- **No thumb angles in a cylinder grip.** Shimawaki left the thumb out because its position "varies greatly among
  individuals". No other source that was read gave them.
- **Cutkosky's 1989 grasp tree** was named in the research but not read. Its details are not in this guide.
- **Grasp names for most of the 33 types** are not confirmed. Only the 16 listed in "Grasp types" were confirmed in
  the Feix text. The names of #25 and #8 in the frequency table are unknown.
- **Numeric grip-force safety margins** (how many percent above slipping) were not found.
- **Wing & Fraser 1983** (the thumb's path is straighter than the index finger's) was named but not read.
- **Barnes work-area radii** (the usual figures are roughly 35-40 cm and 55-65 cm), a **comfortable reach as a fraction
  of arm length**, and "the trunk starts at about 90% of arm length" were not found in any source that was read.
- **Fitts' law** and natural pointing durations of 0.5-1.0 s over 20-40 cm were not confirmed. Only the reach-to-grasp
  durations (Furmanek) are.
- **Jeannerod's own values** were reached only through Heath's citation (about 75%).
- **How a reach `weight=` profile maps to hand speed** is not stated in the guides. Check the hand's speed in playback
  against the 32% peak. Do not assume a weight ramp gives a bell-shaped speed curve.
- **The trunk's joining is the share's amount**, not the studies' rule of WHEN the trunk joins by distance: the hips' rise starts only past 0.95 of the limb's span (see [The body joins a reach](#the-body-joins-a-reach)).
- **Eye-hand timing** (where the eyes go before and during a reach) is in [HUMAN-GAZE-AND-HEAD.md](HUMAN-GAZE-AND-HEAD.md).

## Sources

"Abstract" means only the abstract was read. Authors and titles
are given only as the research note gives them.

**Grasping**

- Napier 1956, *JBJS* 38B:902 (abstract). https://boneandjoint.org.uk/Article/10.1302/0301-620X.38B4.902
- Feix et al. 2016, the GRASP taxonomy, *IEEE Trans Human-Machine Systems* 46(1). https://www.eng.yale.edu/grablab/pubs/Feix_THMS2016.pdf
- Bullock et al. 2013, *IEEE Trans Haptics* 6(3). https://www.eng.yale.edu/grablab/pubs/Bullock_TOH2013_2.pdf
- Shimawaki et al. 2019, *Applied Bionics and Biomechanics* (finger joint angles in a cylinder grip). https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6339738/fullTextXML
- Gülke et al. 2010, *J Hand Surg Am* (abstract; Europe PMC record EXT_ID 20189730). https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:20189730&format=json&resultType=core
- Gülke et al. 2013, *J Hand Surg Eur* (abstract; Europe PMC record EXT_ID 22526512). https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:22526512&format=json&resultType=core
- Lee & Rim 1991, *J Biomed Eng* (abstract; Europe PMC record EXT_ID 2033951). https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:2033951&format=json&resultType=core
- O'Driscoll et al. 1992, the relationship between wrist position, grasp size and grip strength, *J Hand Surg Am* (abstract). https://mayoclinic.elsevierpure.com/en/publications/the-relationship-between-wrist-position-grasp-size-and-grip-stren
- Li, Univ. Pittsburgh MSRC abstract, citing Pryce and Ryu 1991 (secondary). https://sites.pitt.edu/~msrc/publications/2002/li_69.html
- Johansson & Westling 1984, 1987, 1988 (abstracts). https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=AUTH:%22Westling%20G%22%20AND%20AUTH:%22Johansson%20RS%22%20AND%20PUB_YEAR:[1984%20TO%201988]&format=json&resultType=core
- *Candidate, not read:* Cutkosky, *IEEE Trans Robot Autom* 5(3):269-279 (1989).

**Reaching**

- Smeets & Brenner 1999, *Motor Control* 3:237. https://personal.fbw.vu.nl/~jsmeets/1999/grasping-MC99.pdf
- Furmanek et al. 2019, *J NeuroEng Rehabil*. https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6598288/fullTextXML
- Heath et al. 2012, *Front Hum Neurosci*. https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2012.00332/full
- Broome et al. 2019, *Front Neurol*. https://www.frontiersin.org/journals/neurology/articles/10.3389/fneur.2019.00408/full
- Holt et al. 2013. https://www.ebi.ac.uk/europepmc/webservices/rest/PMC3729566/fullTextXML
- Abend, Bizzi & Morasso 1982, *Brain*; Morasso 1981, *Exp Brain Res*; Flash & Hogan 1985, *J Neurosci* 5:1688 (abstracts). https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:4020415%20OR%20(AUTH:%22Morasso%20P%22%20AND%20TITLE:%22spatial%20control%20of%20arm%20movements%22)%20OR%20(AUTH:%22Abend%20W%22%20AND%20TITLE:%22human%20arm%20trajectory%20formation%22)&format=json&resultType=core
- Duarte, BMC minimum-jerk notebook (Hogan & Flash 1984, 1985). https://raw.githubusercontent.com/demotu/BMC/master/notebooks/MinimumJerkHypothesis.ipynb
- CityU, "Online Anthropometry", pp. 34-36. https://personal.cityu.edu.hk/meachan/Online%20Anthropometry/Chapter2/Ch2-34_36.htm
- FAA, Human Factors Design Standard, Appendix B (Tech Ops anthropometrics). https://hf.tc.faa.gov/hfds/download-hfds/hfds_pdfs/App_B_Tech_Ops_Anthropometrics.pdf
- NASA 1978, *Anthropometric Source Book* (RP-1024), through the DoD "Anthropometric Guidelines" on DENIX. https://www.denix.osd.mil/ergo-wg/denix-files/sites/58/2016/04/AnthropometricGuidelines.doc
- INSST, NTP 1088 (Farley, Squires). https://www.insst.es/documentacion/colecciones-tecnicas/ntp-notas-tecnicas-de-prevencion/31-serie-ntp-numeros-1066-a-1101-ano-2016/ntp-1.088-alcance-maximo-y-normal-en-el-plano-horizontal
- Wang, Das & Sengupta 1999, *Ergonomics* 42:638 (abstract). https://digitalcommons.njit.edu/fac_pubs/15975
- Kaminski, Bock & Gentile 1995, *Exp Brain Res*; Ma & Feldman 1995, *J Neurophysiol* (abstracts). https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:8983989%20OR%20EXT_ID:7623104&format=json&resultType=core
- Rossi, Mitnitski & Feldman 2002, *J Physiol*; Dean, Shepherd & Adams 1999, *Gait Posture* (abstracts). https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:11790827%20OR%20EXT_ID:10502647&format=json&resultType=core
- Faity et al. 2021, *Sci Rep*. https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8626510/fullTextXML
- *Candidates, not read:* Wing & Fraser 1983, *Q J Exp Psychol* 35A:297-309; Barnes, *Motion and Time Study*; Fitts 1954, *J Exp Psychol* 47:381.
