using UnrealBuildTool;

// Dem Bones slice 4 (8 Dec): the baked-garment node's face in an AnimBP's graph (UAnimGraphNode_GcBakedGarment) and GcBakedGarmentGraph::Place,
// which puts it in a garment's AnimBP. A graph node lives in an UncookedOnly module: the AnimBP compiler warns on one from an Editor module
// ("is from an Editor Only module, but is placed in a runtime blueprint", BlueprintEditorUtils.cpp), and an uncooked -game session loads
// the graph. A cooked game strips it: what plays is FAnimNode_GcBakedGarment, in GraphCodeGarmentRuntime.
public class GraphCodeGarmentUncookedOnly : ModuleRules
{
	public GraphCodeGarmentUncookedOnly(ReadOnlyTargetRules Target) : base(Target)
	{
		bUsePrecompiled = true;
		bPrecompile = true;
		PrecompileForTargets = PrecompileTargetsType.Any;
		PrivatePCHHeaderFile = "Private/GraphCodeReleasePrivatePCH.h";
		BinariesSubFolder = "BuildOutputs";
		PCHUsage = Target.bBuildEditor ? ModuleRules.PCHUsageMode.UseSharedPCHs : ModuleRules.PCHUsageMode.UseExplicitOrSharedPCHs;
		// The node's class derives from AnimGraph's UAnimGraphNode_Base (a K2 node) and holds the runtime's FAnimNode_GcBakedGarment.
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "AnimGraph", "BlueprintGraph", "GraphCodeGarmentRuntime" });
		// Place reads the RigidBody node (AnimGraphRuntime's AnimNode_RigidBody) and edits the AnimBP (UnrealEd's FBlueprintEditorUtils).
		PrivateDependencyModuleNames.AddRange(new string[] { "AnimGraphRuntime", "UnrealEd" });
	}
}


