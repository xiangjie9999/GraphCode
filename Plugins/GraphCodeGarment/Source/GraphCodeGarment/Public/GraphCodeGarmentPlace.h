// Copyright GraphCode Sdn Bhd. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"

/** A fraction or distance round a ring, with an optional signed adjustment in centimetres. */
struct GRAPHCODEGARMENT_API FGcGarmentPlace
{
	double Base = 0.0;
	bool bBaseIsDistance = false;
	double AdjustCm = 0.0;
};
