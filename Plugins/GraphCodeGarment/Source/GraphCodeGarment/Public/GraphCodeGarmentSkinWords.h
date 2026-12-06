// Copyright GraphCode Sdn Bhd. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"

/**
 * How an `[as=skeletal]` garment takes its weights from the body, said in the recipe (W3, 1 Dec; cards wk-04, hf-02, wk-03; the lead's
 * ruling: plain pass-throughs of the engine's transfer, its own ranges, refused out of range by name): `skin(smooth=12, strength=50%,
 * reach=3%, facing=any, layered)`. Each key sets one option of `FGeometryScriptTransferBoneWeightsOptions` (UE 5.7
 * `GeometryScriptingCore/Public/GeometryScript/MeshBoneWeightFunctions.h`) that `FGcGarmentAsset::Weight` hands the engine's InpaintWeights
 * transfer. Every field unset = NOT WRITTEN: the transfer is today's (normal 90, not layered, no smoothing), so no file without the word changes.
 *
 * Measured (Docs/Research/gap-report-1130-clothing/w3-skin-weights.md): on a loose wide-sleeved top on the MetaHuman, today's options leave 284
 * edges whose weights change by more than half across one edge (the armpits' torso-to-arm tear, worst 1.000); smoothing alone leaves 223;
 * `skin(smooth=12, strength=50%, reach=3%, facing=any, layered)` - the outfit sessions' own recipe - leaves 2 (worst 0.647).
 */
struct FGcGarmentSkinWords
{
	/** `smooth=`: smoothing passes over the transferred weights (`NumSmoothingIterations`, ClampMin 0, ClampMax 100). */
	static constexpr int32 LeastSmooth = 0;
	static constexpr int32 MostSmooth = 100;
	TOptional<int32> Smooth;

	/** `strength=`: how far each pass moves a weight toward its neighbours', 0 to 100 % (`SmoothingStrength`, ClampMin 0, ClampMax 1). */
	TOptional<double> Strength;

	/** `reach=`: how far a garment point looks for the skin it takes, as a share of the body's size (`RadiusPercentage`, ClampMax 2 = 200 %);
	 *  unset, the engine's own reach. */
	static constexpr double MostReachShare = 2.0;
	TOptional<double> ReachShare;

	/** `facing=`: a garment point takes a skin point only where their normals differ by at most this many degrees (`NormalThreshold`, 0 to 180);
	 *  `facing=any` takes the nearest whatever its facing (the engine's -1). Unset: the build's 90. */
	static constexpr double MostFacingDeg = 180.0;
	TOptional<double> FacingDeg;

	/** `layered`: the engine's layered-mesh support (`LayeredMeshSupport`), for cloth lying over cloth. Unwritten: off, as today. */
	bool bLayered = false;

	/**
	 * `blend=off` (W3b, 1 Dec): keep the copied weights where they tear. Unwritten, every weighted garment has its weight seams blended
	 * (`FGcGarmentSkinSeam`, Private/GraphCodeGarmentSkinSeam.h): an edge changing by more than 0.3 has the cloth around it solved again from
	 * either side, as far as its jump needs (1.5-4 cm since 2 Dec, A''; W3b's flat 4 cm where that is no better). Measured (w3b-skin-seams.md):
	 * a fitted tee's armpits 0.87/0.90 -> 0.19/0.22, edges over half 104 -> 0.
	 */
	bool bNoBlend = false;

	/** No key written: the transfer is the build's without the word, byte for byte. */
	bool IsEmpty() const
	{
		return !Smooth.IsSet() && !Strength.IsSet() && !ReachShare.IsSet() && !FacingDeg.IsSet() && !bLayered && !bNoBlend;
	}
};
