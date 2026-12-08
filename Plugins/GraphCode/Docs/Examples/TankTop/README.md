# Tank top

## What it is

A jersey tank top: neck and armhole edges turned twice (three layers of cloth), hemmed, with stitch
rows at the hem, neck and armholes.

## What you need

- The T-posed body: build `../GarmentBodies/TPoseBody.gcshape` first (it makes `/Game/GraphCodeExamples/Garment/SM_TPoseBody`). Every ring in this file is measured on that body.
- The plugin's Garment guides: [GARMENT.md](../../Guides/GARMENT.md) and [GARMENT-PIECES-AND-EDGES.md](../../Guides/GARMENT-PIECES-AND-EDGES.md).

## What it shows

| Line | What it demonstrates |
|---|---|
| `Yoke = profile(0=0%, 1=100%)` | a looseness ramp: fitted at the neck, full at the chest ring |
| `Tank = garment($Neck, $Chest, $Hips, $Hem, loose@1=$Yoke, loose@2=100%, loose@3=0%, fabric=$Jersey) {` | a garment with ramped looseness at three rings |
| `construct(edge=turned(1.9cm))` | every edge turned once by default |
| `rim($Neck, turned(1.5cm, twice))` | an edge turned twice: three layers |
| `T_TankStitches = bake(decal, resolution=2048)` | the stitch rows baked into a decal texture |

## Build it

1. Copy this folder to `Content/GraphCodeExamples/Garment/TankTop/` in your project, and copy `../GarmentBodies/` to `Content/GraphCodeExamples/Garment/`. The paths inside the files use those places; change them together if you move the files.
2. `gc_apply create:true` the body, then the garment. A `.gcgarment` is a whole program: apply it whole.
3. Read every note the build prints, then render it lit from the front, back, both sides and at a grazing angle ([GARMENT.md](../../Guides/GARMENT.md), "Verify the garment as a garment").

## Limits

- The numbers are those the garment was built with on the example body. Re-measure the rings on any other body.
