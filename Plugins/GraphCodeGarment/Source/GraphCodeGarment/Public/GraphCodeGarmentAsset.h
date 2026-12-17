// Copyright GraphCode Sdn Bhd. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GraphCodeGarmentProgram.h"
#include "UObject/StrongObjectPtr.h"

class UDynamicMesh;
class UMaterialInstanceConstant;
class UMaterialInterface;
class USkeletalMesh;
class UTexture2D;
struct FGcHumanBodyLevel;
struct FGcGarmentBuiltRing;
struct FGcGarmentChaosFabric;
struct FGcGarmentClothSolverWords;
struct FGcGarmentClothSpacing;
struct FGcGarmentSkinWords;

/**
 * The vertices of one part placed on a garment, and how they move with the body: at `Stiffness` 1 every
 * one takes the weights where the part sits (`Seat`), so it moves as one piece; at 0 each keeps the
 * weights of the skin under it; between, a blend. `Holds` are the cloth's vertices it holds and how much of
 * each one's motion it takes (GC-GARMENT-SHAPE-PARTS.md §8): that share of its weights, the rest their own.
 */
struct FGcGarmentStiffPart
{
	TArray<int32> Vertices;
	FVector Seat = FVector::ZeroVector;
	double Stiffness = 1.0;
	TArray<TPair<int32, float>> Holds;
};

/**
 * What a `fabric()` line says of its look (13 Nov), set on the material instance a slot wears: `M_GcFabric`'s `FabricColour`, and its
 * `WeaveNormal` drawn at the fabric's gauge with one tile `WeaveCm` across. Unset parts leave the parent's default.
 */
struct FGcGarmentFabricLook
{
	TOptional<FLinearColor> Colour;
	UTexture2D* WeaveNormal = nullptr;
	/** The cloth a tile of `WeaveNormal` covers, in cm (UV0 is the cloth laid flat, 100 cm a tile). 0 with no `WeaveNormal`. */
	double WeaveCm = 0.0;
	/** A woven's weft colour (16 Nov, `WeftColour`): the second of `colour=(#warp, #weft)`, or the one colour again. */
	TOptional<FLinearColor> WeftColour;
	/** A woven's mask (`WeaveMask`, same tile as `WeaveNormal`): R the warp's share of a texel, G one less the slope variance its mip lost. */
	UTexture2D* WeaveMask = nullptr;
	/** `WeaveColourFilter`: warp/weft colour cycles per tile across and down in R/G, average warp coverage in B. */
	TOptional<FLinearColor> WeaveColourFilter;
};

/**
 * BONE1 (1 Dec): where a skinned garment's own swinging chains go, resolved by the build from its `bones()` step (`FGcGarmentBoneWords`) and
 * handed to `WriteSkinned`. Zero counts and spacings are derived there from the cloth and the fabric, and said in the note.
 */
struct FGcGarmentBonePlan
{
	/** The middle of the ring the chains hang from, in the body's space; its height is where the chains start. */
	FVector RootCentre = FVector::ZeroVector;
	/** `round=`: the part of the round (radians about the vertical through `RootCentre`, `AngleFrom` to `AngleTo` counter-clockwise from +X). */
	TOptional<double> AngleFrom;
	TOptional<double> AngleTo;
	/** `to=`: the height the chains end at. Unset: the cloth's lowest point. */
	TOptional<double> EndZ;
	int32 Chains = 0;
	int32 Joints = 0;
	double EveryRoundCm = 0.0;
	double EveryDownCm = 0.0;
	/** 0..1, the rig's meaning. */
	double Dynamic = 1.0;
	/** The body's bones the chains meet (their Physics Asset bodies), already resolved from `collide=` words. */
	TArray<FName> Collide;
	/** The fabric's weight, g/m2, for the chain bodies' mass; 0 unstated. */
	double WeightGsm = 0.0;
	/** The recipe's path, for the stamp Move's relax and bake read (`GraphCodeRig.Source`). */
	FString Source;
	/** BONE1 step 2, appended. `dynamic=$P` / `decay=$P`: (top-to-hem fraction, 0..1 amount) keys; empty, `Dynamic` / `DecayShare` alone. */
	TArray<TPair<double, double>> DynamicKeys;
	TArray<TPair<double, double>> DecayKeys;
	/** `decay=`: the share of a swing lost a second, 0..0.99; below 0 unwritten (from the fabric's weight). */
	double DecayShare = -1.0;
	/** `swing=` / `twist=` in degrees; below 0 unwritten (35, the hem joint 45; and 10). */
	double SwingDeg = -1.0;
	double TwistDeg = -1.0;
	/** `gravity=` as a share of the world's; `smooth=` as a share of the way down. */
	double Gravity = 1.0;
	double Smooth = 0.15;
};

/** How a build's mesh becomes an asset: one writer for the garments and the ring overlay. */
class GRAPHCODEGARMENT_API FGcGarmentAsset
{
public:
	/**
	 * Write the mesh as an ordinary static mesh, rebuilding one already there rather than beside it
	 * (Shape's rule), stamped with its provenance, and saved. `Material` goes into the slot only where the slot is empty
	 * — a new asset, or one nobody dressed — so a rebuild keeps whatever somebody chose (Shape's rule); null keeps the
	 * engine's default. Every writer here takes `bSave`: false leaves what it wrote dirty, `gc_apply save:false`.
	 */
	static bool Write(UDynamicMesh* Mesh, const FString& PackagePath, const FGcGarmentAssetProvenance& Stamp,
		UMaterialInterface* Material, FString& OutError, bool bSave = true, UMaterialInterface* InsideMaterial = nullptr,
		const TArray<UMaterialInterface*>& Palette = {});
	static bool Write(UDynamicMesh* Mesh, const FString& PackagePath, const FGcGarmentAssetProvenance& Stamp,
		UMaterialInterface* Material, FString& OutError, bool bSave, UMaterialInterface* InsideMaterial,
		const TArray<UMaterialInterface*>& Palette, const TMap<int32, FName>& PartSlotNames);

	/**
	 * `[as=skeletal]`: the mesh skinned to `Body` — each vertex weighted as the nearest skin is, on the
	 * body's own skeleton — and written as a skeletal mesh with a detail level for each of `BodyLevels`
	 * (`Levels`), each drawn from the body's own screen size, rebuilt in place like `Write`, and dressed as `Write` dresses. `Skin`: the
	 * garment's `skin()` words for the weight transfer (`Weight`); null, today's transfer. `Bones` (BONE1, 1 Dec): the garment's own swinging
	 * chains - written on its own skeleton `SKEL_<name>` with `PA_<name>` and a post-process `ABP_<name>` beside it, notes in `OutNotes`; null,
	 * the asset as before. `Rims`: the garment's openings, handed to `Weight`.
	 */
	static bool WriteSkinned(UDynamicMesh* Mesh, USkeletalMesh* Body, const TArray<FGcHumanBodyLevel>& BodyLevels,
		const FString& PackagePath, const FGcGarmentAssetProvenance& Stamp, FString& OutError,
		const TArray<FGcGarmentStiffPart>& Parts = {}, UMaterialInterface* Material = nullptr, bool bSave = true, UMaterialInterface* InsideMaterial = nullptr,
		const TArray<UMaterialInterface*>& Palette = {}, const FGcGarmentSkinWords* Skin = nullptr, const FGcGarmentBonePlan* Bones = nullptr,
		TArray<FString>* OutNotes = nullptr);
	static bool WriteSkinned(UDynamicMesh* Mesh, USkeletalMesh* Body, const TArray<FGcHumanBodyLevel>& BodyLevels,
		const FString& PackagePath, const FGcGarmentAssetProvenance& Stamp, FString& OutError,
		const TArray<FGcGarmentStiffPart>& Parts, UMaterialInterface* Material, bool bSave, UMaterialInterface* InsideMaterial,
		const TArray<UMaterialInterface*>& Palette, const FGcGarmentSkinWords* Skin, const FGcGarmentBonePlan* Bones,
		TArray<FString>* OutNotes, const TMap<int32, FName>& PartSlotNames, const TArray<TArray<FVector>>* Rims = nullptr);

	/**
	 * A weighted garment's detail levels, one for each of the body's (`GC-GARMENT-METAHUMAN.md` §7, garment levels):
	 * the first `Mesh` itself, each after it simplified to the body's own share of triangles there; and at every level
	 * a bone the body does not pose there hands its weight to its nearest parent that it does, as the engine folds a
	 * removed bone into its parent. No levels: `Mesh` alone.
	 * INF1 (1 Dec): with `Body`, every level after the first keeps at most as many bones on a vertex as the body itself skins with at that
	 * level (its render data's), the strongest, renormalised - the copied weights carry up to 12 at every level (the engine transfer's ceiling).
	 */
	static TArray<TStrongObjectPtr<UDynamicMesh>> Levels(UDynamicMesh* Mesh, const TArray<FGcHumanBodyLevel>& BodyLevels, USkeletalMesh* Body = nullptr);

	/**
	 * The mesh weighted as the skin it lies on is, with the body's bones — what `WriteSkinned` writes, and what
	 * an `[as=outfit]` line hands the wardrobe writer. `PackagePath` names the asset in a refusal. `Skin` (W3, 1 Dec): the `skin()` words,
	 * each set key replacing one option of the engine's transfer; null or empty, today's transfer. `Rims` (W3c, 8 Dec): the garment's openings
	 * as its build reads them (`FGcGarmentCover::OpeningLoops` of its sheet), each a loop of points, for the weights' smoothing to fade in
	 * from (`FGcGarmentSkinSmooth`); null, it reads them off the cloth.
	 */
	static bool Weight(UDynamicMesh* Mesh, USkeletalMesh* Body, const FString& PackagePath, FString& OutError,
		const TArray<FGcGarmentStiffPart>& Parts = {}, const FGcGarmentSkinWords* Skin = nullptr, const TArray<TArray<FVector>>* Rims = nullptr);

	/**
	 * W3 (1 Dec): the largest change of weights across one edge of a weighted `Mesh` - half the sum over bones of its two ends' difference, 0 the
	 * same weights, 1 none shared - where it is, and how many edges change by more than half, for the build's notes (a torso-to-arm tear at an
	 * armpit reads near 1). Reads only.
	 */
	static FString LargestWeightChange(UDynamicMesh* Mesh);

	/**
	 * What the weights came to, read at the garment's rings, for the build's notes (field report GC-02, 2026-10-23: the author
	 * measured a jacket's weights with per-vertex editor Python, which crashed the editor three times). For each ring: the bones
	 * that carry `Mesh` within 2 cm of it and their shares, and how its points split by lead bone. For each ring in `Seams` (one
	 * another garment of the document also meets, GC-04): the bone of `Body`'s chain the ring sits on (the upper arm, for an
	 * armhole; twist and corrective bones are not the chain), and the ring's distance from the nearer of that bone's joint and the
	 * next one down; 3 cm or more is said, because each panel then bends inside itself. `Line` prefixes each note. Reads only.
	 */
	static void WeightNotes(const UDynamicMesh* Mesh, USkeletalMesh* Body, const TArray<const FGcGarmentBuiltRing*>& Rings,
		const TSet<FString>& Seams, int32 Line, TArray<FString>& OutNotes);

	/** Also counts full-detail garment vertices weighted to bones the body no longer poses at each lower LOD. */
	static void WeightNotes(const UDynamicMesh* Mesh, USkeletalMesh* Body, const TArray<FGcHumanBodyLevel>& BodyLevels,
		const TArray<const FGcGarmentBuiltRing*>& Rings, const TSet<FString>& Seams, int32 Line, TArray<FString>& OutNotes);

	/**
	 * `[as=cloth]` (GC-GARMENT-CLOTH.md §B): a Chaos Cloth Asset on `Body`'s skeleton that simulates in the game — `Mesh` drawn at
	 * each of `BodyLevels` as `[as=outfit]`'s cloth is, every level over `Middle`, the cloth's middle, both weighted from the skin;
	 * each point of `Middle` held to the body or free by `MaxDistanceCm` (0 held), colliding with `Body`'s Physics Asset.
	 * `DensityKgPerM2` 0 and `Friction` below 0 keep the engine's. Rebuilt in place, stamped and saved as `Write` does.
	 */
	/** An asset another writer made and this build changed, saved where it lies (COL1: the outfit's `_Physics` with its skin collider). */
	static bool SaveChanged(UObject* Asset, FString& OutError);

	/**
	 * `[as=cloth]`'s middle weighted from the skin as `Weight` weights, and held: its `MaxDistance` weight layer, each point's
	 * `MaxDistanceCm` (0 held). What `WriteCloth` simulates, and what an outfit built `[as=cloth]` hands its cloth writer.
	 */
	static bool HoldCloth(UDynamicMesh* Middle, const TArray<float>& MaxDistanceCm, USkeletalMesh* Body, const FString& PackagePath,
		FString& OutError, const UDynamicMesh* Drawn = nullptr, const TArray<TArray<FVector>>* Rims = nullptr, TArray<FString>* OutNotes = nullptr);

	/** `Fabric`, `StretchStiffness` (17 Nov, G1): the fabric's bend and stretch as the outfit route hands them (`FGcGarmentClothSimulation`);
	 *  read only at `gc.Garment.ClothAsLaid` 1 - at 0, and when null, the asset keeps the engine node's, as before.
	 *  `Solver` (18 Nov, G1 slice 2): `hang()`'s runtime words; null or empty, the asset is written as before.
	 *  `RecipeText` (10 Dec): the text the cloth is built from, kept on it for its `[bake]` (`GcGarmentBakeSet::StampRecipe`); null keeps none. */
	static bool WriteCloth(UDynamicMesh* Mesh, UDynamicMesh* Middle, const TArray<float>& MaxDistanceCm, USkeletalMesh* Body,
		const TArray<FGcHumanBodyLevel>& BodyLevels, const FString& PackagePath, const FGcGarmentAssetProvenance& Stamp,
		float DensityKgPerM2, float Friction, float ContactCm, float BodyContactCm, const TArray<UMaterialInterface*>& Palette, TArray<FString>& OutNotes,
		FString& OutError, bool bSave = true, const TArray<FGcGarmentStiffPart>& Parts = {},
		const FGcGarmentChaosFabric* Fabric = nullptr, const float* StretchStiffness = nullptr, const FGcGarmentClothSolverWords* Solver = nullptr,
		const FGcGarmentClothSpacing* Spacing = nullptr, const TArray<TArray<FVector>>* Rims = nullptr, const FString* RecipeText = nullptr);

	/** What a texture of the stitch sheet holds, which decides how the engine compresses and reads it. */
	enum class ETexture : uint8
	{
		Colour,
		Normal,
		Mask,
	};

	/**
	 * One texture of the stitch sheet (GC-GARMENT-STITCH.md §5 item 6), `Size` pixels a side, written at `PackagePath` — rebuilt in
	 * place where one is there already, so what reads it keeps reading it — and saved.
	 */
	static UTexture2D* WriteTexture(const FString& PackagePath, int32 Size, const TArray<FColor>& Pixels, ETexture Kind, FString& OutError,
		bool bSave = true);

	/**
	 * `<asset>_Material` (§5 item 7): an instance of `Parent` with the sheet's three textures in its `StitchColour`, `StitchNormal` and
	 * `StitchMask`, rebuilt in place, and saved.
	 */
	static UMaterialInterface* WriteStitched(const FString& PackagePath, UMaterialInterface* Parent, UTexture2D* Colour, UTexture2D* Normal,
		UTexture2D* Mask, FString& OutError, bool bSave = true, const FGcGarmentFabricLook* Look = nullptr);

	/**
	 * `<asset>_Look_<Fabric>` (13 Nov): an unstitched slot's instance of `Parent` carrying only the fabric's look, rebuilt in place, and saved.
	 * The stitched slots carry the same look on their `<asset>_Material` (`WriteStitched`'s `Look`).
	 */
	static UMaterialInterface* WriteFabricLook(const FString& PackagePath, UMaterialInterface* Parent, const FGcGarmentFabricLook& Look,
		FString& OutError, bool bSave = true);

	/**
	 * The fabric-look parameters of an instance (`FabricColour`, `WeaveNormal`, `WeaveCm`) set from `Look`, or - `Look` null - removed, so an
	 * instance rebuilt from a line that no longer says them is what that line alone makes. Public for the look's spec.
	 */
	static void SetFabricLook(UMaterialInstanceConstant& Instance, const FGcGarmentFabricLook* Look);

	/** A slot the builder may re-dress on a rebuild: its plain fabric, or a `_Look_` instance it wrote for this asset (`PackagePath`). */
	static bool BuilderDressed(const UMaterialInterface* Material, const FString& PackagePath);
};
