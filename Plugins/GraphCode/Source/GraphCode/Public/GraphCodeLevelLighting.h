// Copyright GraphCode Sdn Bhd. All Rights Reserved.
//
// `Docs/GC-LIGHTING-BAKE-DESIGN.md` — baking a level's static lighting from a `.gcw`'s `build lighting [quality=…]`.
//
// **CORE OWNS THE WORDS AND THE MEASURE; WORLD OWNS THE BAKE.** Lighting and `built_data` are World's
// (`GC-PRODUCT-SPLIT.md` §5), so the checks that decide whether this editor can bake, and the bake itself, register
// here from GraphCode World exactly as region navigation does (`GraphCodeRegionNavigation.h`). What stays in Core is
// what a Core-only install still needs: the quality words (to parse the line and refuse it by product), and the
// MEASURE of what is unbuilt, which `gc_render` uses to say a level's picture is preview lighting.

#pragma once

#include "CoreMinimal.h"
#include "Engine/EngineTypes.h"
#include "GraphCodeProducts.h"

class UWorld;

/**
 * What of a level's static lighting is built — §7. Read on the game thread from the components themselves, never from
 * `UWorld::NumLightingUnbuiltObjects`: the renderer updates that counter on its own thread, so right after a bake it
 * still says what the last drawn frame saw.
 */
struct GRAPHCODE_API FGcLightingState
{
	/** `r.AllowStaticLighting` — a read-only project setting; 0 means nothing in this project ever bakes. */
	bool bStaticLightingAllowed = false;

	/** `AWorldSettings::bForceNoPrecomputedLighting` on the persistent level. */
	bool bForcedOff = false;

	/** Static-lit static-mesh components (`HasStaticLighting()`), and those with no build data for LOD 0. */
	int32 StaticLitObjects = 0;
	int32 UnbuiltObjects = 0;

	/** Static and stationary lights (`HasStaticShadowing()`), and those with no light build data. */
	int32 StaticLights = 0;
	int32 UnbuiltLights = 0;

	/** The first few unbuilt owners, by actor label, for the sentence. */
	TArray<FString> UnbuiltNames;

	/** This level is one a bake would change: static lighting is allowed and not forced off. */
	bool Bakes() const { return bStaticLightingAllowed && !bForcedOff; }

	/** It bakes, and something in it has no built lighting. A Lumen-only level is never unbuilt. */
	bool IsUnbuilt() const { return Bakes() && (UnbuiltObjects > 0 || UnbuiltLights > 0); }

	/** `"3 object(s) and 1 light(s) (Floor, Crate, Sun)"` — the shared clause of every sentence that reports this. */
	FString Describe() const;
};

/** What a bake would do, from the checks that run before anything is written (and on a dry run). */
struct GRAPHCODE_API FGcLightingBakePlan
{
	ELightingBuildQuality Quality = Quality_Preview;

	/** Every level the bake reads: the persistent level and each visible loaded sub-level, by package name. */
	TArray<FString> Levels;

	FGcLightingState Before;
};

/** What a bake did. Filled once, on the game thread, when the bake is over. */
struct GRAPHCODE_API FGcLightingBakeResult
{
	/** The engine computed the lighting AND imported it into the level: `Succeeded`, then `Kept`, and no `Failed`. */
	bool bApplied = false;

	/** `task_cancel` or the task's timeout stopped it; nothing was applied. */
	bool bCancelled = false;

	/** Computed, and waiting on the engine's own "Apply Now" button because it could not apply by itself. */
	bool bStalled = false;

	/** Why, when it did not apply: the engine's failure, the stall's failed condition, or the cancel. */
	FString Refusal;

	double Seconds = 0.0;

	FGcLightingState After;

	/** The `LightingResults` message log's errors and warnings, capped; `MessagesTotal` is the uncapped count. */
	TArray<FString> Messages;
	int32 MessagesTotal = 0;

	/** Packages the bake's save wrote, and why the save failed when it did. */
	TArray<FString> Saved;
	FString SaveRefusal;
};

/** A bake in flight. Every member is called on the game thread. */
class GRAPHCODE_API IGcLightingBake
{
public:
	virtual ~IGcLightingBake() = default;

	/** The engine is no longer baking, or it stalled at the import, or the start failed at once. Cheap. */
	virtual bool IsDone() const = 0;

	/** Stop at the engine's next check. `IsDone` follows once the engine has let go. */
	virtual void Cancel() = 0;

	/** One line for `task_status`: the stage and the seconds so far. */
	virtual FString Progress() const = 0;

	/** Once, after `IsDone`: saves what the bake wrote and says what happened. */
	virtual FGcLightingBakeResult Finish() = 0;
};

/** World's checks: false with a sentence when this editor cannot bake the open level now. Writes nothing. */
using FGcLightingPlanner = TDelegate<bool(UWorld* /*World*/, ELightingBuildQuality /*Quality*/,
	FGcLightingBakePlan& /*OutPlan*/, FString& /*OutRefusal*/)>;

/** World's bake: started, or null with a sentence. Call only after the planner said yes in the same write. */
using FGcLightingStarter = TDelegate<TSharedPtr<IGcLightingBake>(UWorld* /*World*/,
	ELightingBuildQuality /*Quality*/, FString& /*OutError*/)>;

class GRAPHCODE_API FGraphCodeLevelLighting
{
public:
	static bool Register(EGcProduct Product, FGcLightingPlanner Planner, FGcLightingStarter Starter, FString& OutError);
	static void Unregister(EGcProduct Product);
	static bool IsAvailable();

	static bool Plan(UWorld* World, ELightingBuildQuality Quality, FGcLightingBakePlan& OutPlan, FString& OutRefusal);

	/** A bake writes the level's build data, so it is admitted, by the level's package name; `DocumentPath` (the `.gcw` the
	 * line came from) is only the fallback when the world has no package. */
	static TSharedPtr<IGcLightingBake> Start(UWorld* World, ELightingBuildQuality Quality,
		const FString& DocumentPath, FString& OutError);

	/** §7's measure, for any world; a null world reads as "does not bake". */
	static FGcLightingState Measure(const UWorld* World);

	/** `preview`, `medium`, `high`, `production` — the engine's four levels, lower-cased. */
	static bool ParseQuality(const FString& Word, ELightingBuildQuality& OutQuality);
	static FString QualityWord(ELightingBuildQuality Quality);

	/** `"preview | medium | high | production"`, for refusals and help. */
	static FString QualityWords();
};
