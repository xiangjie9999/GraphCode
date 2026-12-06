using UnrealBuildTool;

// What a garment needs in a shipped game. It ships inside customer games: no licence, activation or editor code here, and no cloth
// plugin dependency - it drives the engine's Chaos cloth component through its reflected API, so a project with Chaos Cloth Asset
// off loads it and it finds no cloth to lead.
public class GraphCodeGarmentRuntime : ModuleRules
{
	public GraphCodeGarmentRuntime(ReadOnlyTargetRules Target) : base(Target)
	{
		bUsePrecompiled = true;
		BinariesSubFolder = "BuildOutputs";
		PCHUsage = Target.bBuildEditor ? ModuleRules.PCHUsageMode.UseSharedPCHs : ModuleRules.PCHUsageMode.UseExplicitOrSharedPCHs;
		// It ships in customer games: keep its PCH object inside this plugin so a recipient can link without this host.
		if (!Target.bBuildEditor)
		{
			bPrecompile = true;
			PrecompileForTargets = PrecompileTargetsType.Any;
			PrivatePCHHeaderFile = "Private/GraphCodeGarmentRuntimePrivatePCH.h";
		}
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine" });
	}
}


