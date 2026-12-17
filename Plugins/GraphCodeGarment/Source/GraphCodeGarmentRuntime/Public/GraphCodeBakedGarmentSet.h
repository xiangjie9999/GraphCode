// Copyright GraphCode Sdn Bhd. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Engine/AssetUserData.h"
#include "Engine/DataAsset.h"

#include "GraphCodeBakedGarmentSet.generated.h"

class UAnimSequence;
class UAnimSequenceBase;
class USkeleton;

/**
 * What `[bake]` wrote for one body clip, on the garment clip it wrote (bones lane, 8 Dec; GC-GARMENT-GAME-WARDROBE.md): the set it
 * belongs to, and the body clip it was baked from, as that clip was then.
 */
UCLASS()
class GRAPHCODEGARMENTRUNTIME_API UGcBakedClipData : public UAssetUserData
{
	GENERATED_BODY()

public:
	/** The bake set this clip was fitted in: every clip of a set shares one skin. */
	UPROPERTY(VisibleAnywhere, Category = "Baked garment")
	FString SetId;

	/** The body clip's content when it was baked; a rebuilt body clip no longer matches, and its twin is then stale. */
	UPROPERTY(VisibleAnywhere, Category = "Baked garment")
	FString SourceClipHash;

	/** The body clip this garment clip was baked over. */
	UPROPERTY(VisibleAnywhere, Category = "Baked garment")
	TSoftObjectPtr<UAnimSequenceBase> BodyClip;
};

/** One body clip of a bake set and the garment clip baked over it. */
USTRUCT(BlueprintType)
struct GRAPHCODEGARMENTRUNTIME_API FGcBakedClip
{
	GENERATED_BODY()

	/** The body clip, as the body's players name it. */
	UPROPERTY(VisibleAnywhere, Category = "Baked garment")
	TSoftObjectPtr<UAnimSequenceBase> BodyClip;

	/** The garment clip: the chain bones' tracks over the body clip's length, on the set's skeleton. */
	UPROPERTY(VisibleAnywhere, Category = "Baked garment")
	TObjectPtr<UAnimSequence> Twin;

	/** The body clip's content when it was baked. */
	UPROPERTY(VisibleAnywhere, Category = "Baked garment")
	FString SourceClipHash;

	/** The body clip was rebuilt after the bake: the twin still plays (at the same fraction of its length), and the build note lists it. */
	UPROPERTY(VisibleAnywhere, Category = "Baked garment")
	bool bStale = false;
	/** The body clip's `[settle=]` when it was baked: a later bake of the set records this clip again with it, s. */
	UPROPERTY(VisibleAnywhere, Category = "Baked garment")
	double SettleSeconds = 0.0;
};

/**
 * One garment's bake on one character, `BAKE_<Garment>_<Character>`: the skeleton its baked mesh is skinned to, the chain bones the bake
 * moves, and each baked body clip with its garment clip. The garment's playing node maps each of the body's playing clips to its twin
 * through it; a body clip with no entry here has no twin, and its share holds the chains' bind (the garment plays skinned to the body),
 * or plays on the garment's live springs when the garment declares them (`bLiveSprings`).
 */
UCLASS(BlueprintType)
class GRAPHCODEGARMENTRUNTIME_API UGcBakedGarmentSet : public UDataAsset
{
	GENERATED_BODY()

public:
	/** Every clip of the set was fitted with one skin; a new set id means a new skin. */
	UPROPERTY(VisibleAnywhere, Category = "Baked garment")
	FString SetId;

	/** `SKEL_<Name>`: the body's bones the garment is skinned to, and its chains. */
	UPROPERTY(VisibleAnywhere, Category = "Baked garment")
	TObjectPtr<USkeleton> Skeleton;

	/** The bones the garment clips key: the chains, as `bones()` names them. Every other bone comes from the body. */
	UPROPERTY(VisibleAnywhere, Category = "Baked garment")
	TArray<FName> ChainBones;

	UPROPERTY(VisibleAnywhere, Category = "Baked garment")
	TArray<FGcBakedClip> Clips;

	/**
	 * The garment declares `bones()`, its live spring chains: a body clip with no twin plays on them. False when the bake made the chains
	 * itself: such a clip then holds the chains' bind, and the garment plays skinned to the body (owner, 8 Dec).
	 */
	UPROPERTY(VisibleAnywhere, Category = "Baked garment")
	bool bLiveSprings = false;

	/** The entry for `BodyClip`, or null when it has no twin. */
	const FGcBakedClip* Find(const UAnimSequenceBase* BodyClip) const;
};
