// Copyright GraphCode Sdn Bhd. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimNodeBase.h"
#include "UObject/ObjectKey.h"

#include "AnimNode_GcBakedGarment.generated.h"

class UAnimInstance;
class UAnimSequence;
class UAnimSequenceBase;
class UGcBakedGarmentSet;

/** A baked twin the garment plays this frame: the clip, where in it, and its share of the body's pose. */
struct FGcBakedGarmentPlay
{
	const UAnimSequence* Twin = nullptr;
	const UAnimSequenceBase* BodyClip = nullptr;
	float Time = 0.f;
	float Weight = 0.f;
};

/**
 * Plays a garment's baked clips in step with the body it hangs from (Dem Bones slice 4, GAME-WARDROBE1). It sits in the garment's
 * post-process AnimBP just before the output pose, after the springs (the RigidBody node) where the set declares them, else after the
 * copied body pose (`GcBakedGarmentGraph::Place` puts it there).
 *
 * Before each update, on the game thread, it reads what the body is playing: the body is the skeletal mesh the garment is attached under,
 * as CopyPoseFromMesh's `bUseAttachedParent` finds it, or that mesh's leader-pose mesh. It reads every anim instance the body runs (its
 * main one, its linked ones and its post-process one): their sequence players, each blend space's samples and each montage's current
 * segment, each with its time and its weight in the body's pose. Additive clips are left out.
 *
 * A body clip the set bakes plays its twin, sampled at the body clip's time (at the same fraction of its length, where a stale twin's
 * length differs), at the body clip's weight, on the set's chain bones only. An entry with no twin counts as no entry. The weight no twin
 * takes (unbaked clips, and whatever no clip covers) holds the chains at their bind, bone-local, so the garment plays skinned to the body
 * (owner, 8 Dec: "live spring only when declared as so"); where the set declares live springs (`bLiveSprings`: the recipe has bones()), it
 * stays on the input pose instead: the springs. Where the weights it reads add up to more than the whole pose (stacked slots, say), each is
 * taken as its share of their sum. The body's bones always come from the input.
 *
 * Attached under its body, the garment ticks after it (attaching makes the parent a tick prerequisite, as for CopyPoseFromMesh), so it
 * reads the body's clips of the same frame.
 *
 * Its garment's bounds follow its wearer's (the lead, 8 Dec 20:44, gate G1): a baked garment's own bounds are its mesh's box carried by its
 * root bone (USkinnedMeshComponent::CalcMeshBound), which do not travel with the body's pose, so a travelling wearer's garment was culled
 * in a side view. Where the garment's own attach parent is a skinned mesh (the wearer), the first update that finds the body sets the
 * garment's `bUseAttachParentBound`: its bounds are then its parent's. Where something else sits between them (a plain scene component,
 * whose bounds are not the wearer's) it changes nothing and warns once: attach the garment directly under the wearer, or give it bounds.
 * Moved to another parent, it is settled again (a flag it set is taken back under a parent that is not skinned).
 */
USTRUCT(BlueprintInternalUseOnly)
struct GRAPHCODEGARMENTRUNTIME_API FAnimNode_GcBakedGarment : public FAnimNode_Base
{
	GENERATED_BODY()

	/** The pose the baked clips play over: the springs' (RigidBody's) output where the set declares them, else the copied body pose. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = Links)
	FPoseLink Source;

	/** The garment's baked clips on this character (BAKE_<Garment>_<Character>). None plays the input as it is. */
	UPROPERTY(EditAnywhere, Category = Settings)
	TObjectPtr<UGcBakedGarmentSet> Set = nullptr;

	// FAnimNode_Base
	virtual void Initialize_AnyThread(const FAnimationInitializeContext& Context) override;
	virtual void CacheBones_AnyThread(const FAnimationCacheBonesContext& Context) override;
	virtual void Update_AnyThread(const FAnimationUpdateContext& Context) override;
	virtual void Evaluate_AnyThread(FPoseContext& Output) override;
	virtual void GatherDebugData(FNodeDebugData& DebugData) override;
	virtual bool HasPreUpdate() const override { return true; }
	virtual void PreUpdate(const UAnimInstance* InAnimInstance) override;

	/** What the last update read: the twins it plays. */
	const TArray<FGcBakedGarmentPlay>& GetPlays() const { return Plays; }
	/** What the last update read: the weight left on the input pose (the springs), on the chain bones. */
	float GetInputWeight() const { return InputWeight; }
	/** What the last update read: the weight holding the chain bones at their bind (no live springs declared). */
	float GetBindWeight() const { return BindWeight; }
	/** What the last update read: the weight of body clips with no twin. */
	float GetUnbakedWeight() const { return UnbakedWeight; }
	/** The chain bones it plays, as the last bone cache found them on the garment. */
	int32 GetChainBoneCount() const { return Chain.Num(); }

private:
	/** `Clip`'s twin in the set (`UGcBakedGarmentSet::Find`), or null when it has none (or its entry has no twin). */
	const UAnimSequence* TwinOf(const UAnimSequenceBase* Clip);

	TArray<FGcBakedGarmentPlay> Plays;
	float InputWeight = 1.f;
	float UnbakedWeight = 0.f;
	float BindWeight = 0.f;
	TArray<FCompactPoseBoneIndex> Chain;
	/** Where `Find` found each body clip in `EntriesOf`'s clips: checked again at every use, so an edited set is never read stale. */
	TMap<FObjectKey, int32> EntryOf;
	FObjectKey EntriesOf;
	/** The set whose chain bones the bone cache last warned were missing from the garment: once per set. */
	FObjectKey ChainWarnedOf;
	/** The garment whose bounds `PreUpdate` last settled (made to follow its wearer's, or warned they cannot), and its attach parent
	 *  then: settled again only when either changes. */
	FObjectKey BoundsSettledOf;
	FObjectKey BoundsParentOf;
	/** Whether this node set the garment's `bUseAttachParentBound` (so it takes it back if the garment leaves its wearer). */
	bool bBoundsFollowSetHere = false;
};
