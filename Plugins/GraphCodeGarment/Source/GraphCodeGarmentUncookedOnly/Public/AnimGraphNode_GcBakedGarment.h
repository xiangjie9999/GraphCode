// Copyright GraphCode Sdn Bhd. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "AnimGraphNode_Base.h"
#include "AnimNode_GcBakedGarment.h"

#include "AnimGraphNode_GcBakedGarment.generated.h"

class UAnimBlueprint;
class UGcBakedGarmentSet;

/** The editor's face of `FAnimNode_GcBakedGarment`: a garment's baked clips, played in step with its body. */
UCLASS()
class GRAPHCODEGARMENTUNCOOKEDONLY_API UAnimGraphNode_GcBakedGarment : public UAnimGraphNode_Base
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, Category = Settings)
	FAnimNode_GcBakedGarment Node;

	// UEdGraphNode
	virtual FText GetNodeTitle(ENodeTitleType::Type TitleType) const override;
	virtual FText GetTooltipText() const override;
	virtual FLinearColor GetNodeTitleColor() const override;
	// UAnimGraphNode_Base
	virtual FString GetNodeCategory() const override;
};

namespace GcBakedGarmentGraph
{
	/**
	 * Puts the baked-garment node in a garment's AnimBP (Dem Bones slice 4), playing `Set`, just before the output pose, after whatever
	 * feeds the output: the springs (the RigidBody node, seen through the space conversions the schema puts around it), or, with no
	 * springs, the copied body pose (Copy Pose From Mesh). A set that declares no live springs (`bLiveSprings` false: the recipe has no
	 * bones()) plays its unbaked clips at the chains' bind, so Place takes the springs out of the output's chain (the RigidBody node and its
	 * conversions) and feeds the node what fed them. A set that declares live springs needs them there.
	 *
	 * Called again it adds no second node: it sets the one there to `Set` (taking the springs out as above, and any more baked-garment nodes,
	 * made by hand). With `Set` null it takes the node out and feeds the output from what fed it; with no node there it changes nothing.
	 *
	 * It edits the graph only: the caller compiles the AnimBP and saves it (as `GcGarmentBones::WriteAnimBP` does). False with the reason in
	 * `OutError`, the graph unchanged, when: the AnimBP has no AnimGraph with an output pose; nothing feeds the output; `Set` declares live
	 * springs and no RigidBody node feeds the output (write the AnimBP with bones() to get them; Place can't make their settings); the springs
	 * can't be taken out with their pose fed on; or a node made by hand can't be. A wiring failure after a change (not expected: every pin is
	 * checked first) is false too, its reason saying how the graph was left.
	 */
	GRAPHCODEGARMENTUNCOOKEDONLY_API bool Place(UAnimBlueprint& Blueprint, UGcBakedGarmentSet* Set, FString& OutError);
}
