# GRAPHCODE.md — read this first, every session

*For any AI agent working in a project that has GraphCode installed. Read this
file at the start of every session and again before any GraphCode work you would otherwise do from
memory. It is short on purpose: it holds the rules and the map, and every detail lives one layer
down.*

## Start with Marketplace precedent

Before authoring an asset, recipe or workflow, search the [GraphCode
Marketplace](Docs/Guides/MARKET.md) for the closest precedent. Inspect how the pack is built.
Reuse it when it fits. Adapt its recipe, materials, proportions or behaviour wherever the
task needs a change. If only part fits, use that part and build the missing piece.

## Pick the route by the job and its scope

These are the defaults. The Marketplace comes first in every row. Leave a default only for the reason its
row names, and say in one line why you left it.

| The job | Default route | Leave it when |
|---|---|---|
| Anything that is not C++: Blueprints, widgets, materials, data, input, levels, AI graphs, sequences | **GraphCode**: `gc_read`, then `gc_apply` | Never. Not editor Python, console commands or a change clicked in by hand. C++ is written and built the ordinary way |
| A mesh: a prop, furniture, a building piece, a rock | Model it in **Blender** (BlenderKit sources included) and send it through **Integrate** ([BLENDER-SETUP.md](Docs/Guides/BLENDER-SETUP.md), [import route](Docs/Guides/AUTHORING.md#integrate-bring-an-external-source-across-a-boundary)) | A Market pack fits, or the mesh must stay a text recipe (a parametric kit, damage variants): **Shape** ([GCSHAPE.md](Docs/Guides/GCSHAPE.md)) |
| A small scene: a room, an interior, a courtyard, an arena on a flat floor | Its meshes from Blender through Integrate, placed in a **Core level** (`kind:level`) at the positions they have in Blender | It needs real ground: then it is the next row |
| An outdoor place on real ground: terrain, water, foliage spread over land, PCG scatter, roads and plots on slopes, a streamed open world | **World** (`.gcw`, [ENVIRONMENTS.md](Docs/Guides/ENVIRONMENTS.md)); its buildings and props still come from the mesh row | It fits on a flat floor of placed meshes: then it is a small scene |
| Testing gameplay | **Play**: `gc_play` starts the game, drives its input, captures and queries what happened ([VALIDATION.md](Docs/Guides/VALIDATION.md)) | Never: a mechanic is tested by playing it |
| A human animation | **`.gcrig`** for the body (a MetaHuman uses its adapter), a **Kimodo** prompt clip for the motion, **`.gcmove`** on top: `keys=`, planted feet, held things ([GENERATED-MOTION.md](Docs/Guides/GENERATED-MOTION.md)) | A held blade's cut, an animal or a creature: hand-posed `.gcmove` ([GCMOVE.md](Docs/Guides/GCMOVE.md)). A precise move the person can film: offer [motion from a video](Docs/Guides/MOTION-FROM-VIDEO.md) |
| A character seen up close: the player, a face in dialogue, a cinematic lead | **MetaHuman** through `.gchuman`, dressed with **Garment**, hair with **Groom** ([CHARACTERS.md](Docs/Guides/CHARACTERS.md)) | — |
| A character seen only at a distance (crowds, background people, far enemies), and any creature or animal | A **3D model generator** such as Meshy, cleaned with the Market guide `GraphCode/CleanGeneratedMesh`, rigged with `.gcrig`, animated as above ([the generated-model route](Docs/Guides/CAPABILITY-MAP.md#organic-objects-and-characters-the-generated-model-route)) | The camera comes close to a person: the MetaHuman row |

**World or not is a question of scope.** Ask how big the playable space is and what it stands on. A room, an
interior or one level of placed meshes on a flat floor is a Core level: World adds nothing there, and it is a
licensed product where Core, Shape and Integrate are free for personal use. Choose World once the place needs
real ground (terrain, water, foliage over land, PCG or streaming), and keep its placed meshes in the level as before.

**Kimodo runs on the person's machine and is set up once** ([GENERATED-MOTION-SETUP.md](Docs/Guides/GENERATED-MOTION-SETUP.md):
an NVIDIA GPU with 8 GB, about 30 GB of disk). If it is not set up, say what it needs and set it up; if the machine falls
short, write the motion by hand in `.gcmove`. A paid generation, such as a Meshy model, spends the person's money: ask first.

## 1. Memory is the last authority, not the first

What you remember about GraphCode (from training, an earlier session, another project or a
transcript) was true of some other build. Grammar, verbs, defaults and limits change between
releases. **Before you write, claim or plan anything from memory, check it against the installed
build.** When the two disagree, the installed build wins and your memory is wrong.

The order of authority, highest first:

1. **The installed tool's own answer.** `unreal_info` for what is installed and running; a verb
   called with `{ "help": true }` for its parameters and values; `gc_describe` for a kind, block,
   token, program or native type. These are generated from the code you are calling.
2. **The capability registry** (`Resources/mcp-bridge/graphcode-capabilities.json`, summarised in
   [CAPABILITY-MAP.md](Docs/Guides/CAPABILITY-MAP.md)): what each product covers.
3. **These guides** (`Docs/Guides/`): methods, order of work, verification and lessons.
4. **The project's own documents**: its goal, decisions, paths and open work.
5. **Your memory**: a hint of where to look, never a source to quote.

## 2. Before you say GraphCode cannot do something

Most "missing features" reported from the field already existed under another spelling. Before you
write a workaround, a helper script or a request for new grammar:

1. Open the entry guide for the file kind (§4) and read its **"You want → write"** table.
2. Ask the tool: `gc_describe kind:"<kind>"` for the topic index, then the block you need; call the
   verb with `{ "help": "<parameter>" }`.
3. Search the guides for the effect you want (`join`, `mirror`, `fade`, `lods`...), not only the
   word you expected.
4. Read [LESSONS.md](Docs/Guides/LESSONS.md) for the failure you are seeing.

Only then call it a gap — and quote the help answer that shows it is one.

## 3. How the documents are layered

Each layer is more detailed than the one above it and links only downward. Read one route at a
time; never load the whole tree.

```text
Layer 0  GRAPHCODE.md (this file) ........ rules, authority, the map
Layer 1  routers ......................... which product, which verb, which guide
         Docs/Guides/README.md ........... route by task
         Docs/Guides/CAPABILITY-MAP.md ... which product owns which kind
         Docs/Guides/TOOLS.md ............ which verb, and how to write safely
Layer 2  entry guides .................... one per file kind, read before its first line
Layer 3  method guides ................... the ones each entry guide lists for your situation
Layer 4  exact grammar ................... the tool's help and gc_describe, never copied into docs
```

A guide never restates exact grammar from layer 4; it names the verb and tells you to ask for it.
If a guide and the tool's help disagree, the help is right and the guide is stale.

## 4. Layer 2: the entry guide for each kind

**Before the first line of any of these files, open its entry guide and read every guide it lists
for what your file does, plus the shipped example it names.** A step a guide states is never
skipped because the rig or tool lacks something: fix the rig or tool, or report the refusal.

| You are writing | Entry guide |
|---|---|
| a mesh or small scene made in Blender, sent through Integrate | [BLENDER-SETUP.md](Docs/Guides/BLENDER-SETUP.md), then the [import route](Docs/Guides/AUTHORING.md#integrate-bring-an-external-source-across-a-boundary) |
| `.gcshape` — a mesh kept as a text recipe: kits, damage variants, Market packs | [GCSHAPE.md](Docs/Guides/GCSHAPE.md) |
| `.gcmove` — any animation | [GCMOVE.md](Docs/Guides/GCMOVE.md) |
| `.gcmove` — a human animation from a text prompt, with key poses (start here for a new human action) | [GENERATED-MOTION.md](Docs/Guides/GENERATED-MOTION.md) |
| `.gcrig` — joints, limits, contacts, skinning | [GCRIG.md](Docs/Guides/GCRIG.md) |
| `.gcgroom` — hair, fur, brows, stubble | [GROOM.md](Docs/Guides/GROOM.md) |
| `.gcgarment` — clothing and armour, or a ready-made clothing mesh worn on a body | [GARMENT.md](Docs/Guides/GARMENT.md); an imported mesh, [GARMENT-IMPORTED-MESH.md](Docs/Guides/GARMENT-IMPORTED-MESH.md) |
| `.gchuman` — a MetaHuman identity, likeness, skin, face | [GCHUMAN.md](Docs/Guides/GCHUMAN.md) |
| a Niagara system — fire, smoke, sparks, magic, impacts | [EFFECTS.md](Docs/Guides/EFFECTS.md) |
| a Blueprint, level, widget, material or other `.gc` asset | [TOOLS.md](Docs/Guides/TOOLS.md), then [AUTHORING.md](Docs/Guides/AUTHORING.md) |
| `.gcw` / `.gcs` — terrain, water, foliage, navigation | [ENVIRONMENTS.md](Docs/Guides/ENVIRONMENTS.md) |
| `.gcp` — driving the running game, captures, gameplay tests | [VALIDATION.md](Docs/Guides/VALIDATION.md) |
| a ready-made recipe, guide or skill (damage, kits, pose libraries) | `unreal_gc_market`, then [MARKET.md](Docs/Guides/MARKET.md) |

Making game content or presentation of any kind? Read the common head of
[ASSET-QUALITY.md](Docs/Guides/ASSET-QUALITY.md) first, every time: everything above its heading
"The workflow for constructed 3D assets" (the quality bar, and the table of what to plan and check
for each medium: models, animation, VFX, UI, audio, cinematics). Read from that heading on only
when you build a constructed 3D thing (a model, garment, hair or character). Unfamiliar or complex work? [RESEARCH-AND-PLAN.md](Docs/Guides/RESEARCH-AND-PLAN.md)
before building.

## 5. Golden rules for every route

- **Marketplace first.** Find the closest precedent before authoring and adapt it as needed.
- **Read before writing.** `gc_read` the asset; use `dry_run` where offered; verify the exact asset,
  graph or actor before changing it.
- **One state, one word:** `saved` is the file on disk; `live` is the editor with unsaved edits.
- **Every write is `gc_apply`**; creating any asset is `gc_apply create:true`. A long build:
  `wait:0`, keep working, collect with `unreal_info include:["tasks"]`.
- **A build's notes are part of its result.** Read every warning before rendering; a warning you
  skipped is the first thing to check when the render looks wrong.
- **Prove it the way the player sees it**: render, play back or play — [VALIDATION.md](Docs/Guides/VALIDATION.md).
- **Deleting needs explicit intent** from the person and a verified target.

## 6. Pointing your project at this file

A project's own agent instructions (`CLAUDE.md`, `AGENTS.md` or equivalent) should carry this one
line, so every session starts here instead of from memory:

```text
Before any GraphCode work, read <GraphCode plugin>/GRAPHCODE.md and pick the route for the job from its table. Search the GraphCode Marketplace for precedent before authoring and adapt what you find as needed. Use installed help for grammar and limits.
```

[SETUP.md](SETUP.md) writes that line for you when it sets up a project. The GraphCode MCP server
also repeats it to every client that connects.
