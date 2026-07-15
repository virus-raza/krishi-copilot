from ..schemas.diagnosis import ActionPlan, DiagnosisReport
from .context_builder import BuiltContext


class MockDiagnosisGenerator:
    def generate(self, context: BuiltContext) -> DiagnosisReport:
        crop = context.input.metadata.get("crop") or "Unknown crop"
        text = (context.input.text or "").lower()

        if "yellow" in text:
            issue = "Possible leaf yellowing stress"
            explanation = (
                "The input mentions yellowing, which can be linked to nutrient stress, water stress, "
                "pest pressure, or disease. This is a mock report and should be confirmed with better context."
            )
        else:
            issue = "Needs more crop context"
            explanation = (
                "The current input is not enough for a confident diagnosis. The system needs crop, symptom, "
                "duration, and field condition details."
            )

        sources = context.retrieved_sources[:3]
        confidence = 0.52 if sources else 0.35

        return DiagnosisReport(
            crop=crop,
            detected_issue=issue,
            confidence=confidence,
            severity="medium" if confidence >= 0.5 else "unknown",
            explanation=explanation,
            action_plan=ActionPlan(
                today=[
                    "Inspect affected leaves closely and note whether symptoms start on older or newer leaves.",
                    "Check soil moisture before adding fertilizer or treatment.",
                ],
                next_three_days=[
                    "Monitor whether symptoms spread to nearby plants.",
                    "Capture a clear image of affected leaves for future vision analysis.",
                ],
                next_week=[
                    "Review irrigation, drainage, and nutrient schedule.",
                ],
                prevention=[
                    "Avoid applying chemical treatment without source-backed diagnosis.",
                ],
            ),
            organic_options=["Improve airflow and remove heavily damaged leaves when appropriate."],
            low_cost_options=["Record symptoms, recent weather, and fertilizer history before buying inputs."],
            preventive_measures=["Use local agricultural advice before high-risk treatment decisions."],
            follow_up_questions=[
                "Which crop variety is this?",
                "How many days have the symptoms been visible?",
                "Did rainfall or fertilizer application happen recently?",
            ],
            sources=sources,
        )
