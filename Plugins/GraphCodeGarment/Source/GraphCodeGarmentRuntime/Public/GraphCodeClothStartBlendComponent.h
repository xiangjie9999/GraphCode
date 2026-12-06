// Copyright GraphCode Sdn Bhd. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"

#include "GraphCodeClothStartBlendComponent.generated.h"

class UPoseableMeshComponent;
class USkeletalMeshComponent;
class USkinnedMeshComponent;

/** One animated mesh of the actor and the cloth it leads: the pose the cloth follows while the blend runs. */
USTRUCT()
struct FGraphCodeClothStartBlendLead
{
	GENERATED_BODY()

	UPROPERTY(Transient)
	TWeakObjectPtr<USkeletalMeshComponent> Animated;

	UPROPERTY(Transient)
	TObjectPtr<UPoseableMeshComponent> Pose;

	UPROPERTY(Transient)
	TArray<TWeakObjectPtr<USkinnedMeshComponent>> Cloths;
};

/**
 * Starts every Chaos cloth on its actor in the pose its garment was built in (the body's reference pose) and leads it into the character's
 * animation over BlendSeconds, at spawn and whenever the cloth would be reset (a turn past the cloth's own teleport rotation threshold, or
 * RestartBlend). The engine alone snaps a reset cloth straight into the current pose: a garment built in the reference pose then starts with
 * the hand in the skirt and an inner layer through the one over it. While the blend runs, the cloth's held parts (a waistband, the
 * shoulders) follow the blended pose.
 */
UCLASS(ClassGroup = (GraphCode), meta = (BlueprintSpawnableComponent, DisplayName = "GraphCode Cloth Start Blend"))
class GRAPHCODEGARMENTRUNTIME_API UGraphCodeClothStartBlendComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UGraphCodeClothStartBlendComponent();

	/** Seconds over which the cloth is led from the pose it was built in into the animation. 0 is the engine's own snap. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "GraphCode|Cloth", meta = (ClampMin = "0", UIMin = "0", UIMax = "2", Units = "s"))
	float BlendSeconds = 0.5f;

	/** Resets the actor's cloth in the pose it was built in and blends it into the animation again: call it after moving the character yourself. */
	UFUNCTION(BlueprintCallable, Category = "GraphCode|Cloth")
	void RestartBlend();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	void FindCloth();
	void HandBack();

	UPROPERTY(Transient)
	TArray<FGraphCodeClothStartBlendLead> Leads;

	float Elapsed = 0.f;
	bool bBlending = false;
	bool bFound = false;
	TArray<FQuat> LastRotation;
};
