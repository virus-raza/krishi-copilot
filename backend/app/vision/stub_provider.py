from .provider import VisionAnalysisRequest, VisionAnalysisResult


class StubVisionProvider:
    provider_name = "stub_vision"

    async def analyze(self, request: VisionAnalysisRequest) -> VisionAnalysisResult:
        symptoms = ["image received", "analysis pending real vision provider"]
        if request.metadata.get("crop_hint"):
            symptoms.append(f"crop hint: {request.metadata['crop_hint']}")

        return VisionAnalysisResult(
            crop=request.metadata.get("crop_hint"),
            visible_symptoms=symptoms,
            possible_issues=[],
            confidence=0.0,
        )
