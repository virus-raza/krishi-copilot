from ..guardrails.validator import ValidationResult
from ..schemas.diagnosis import DiagnosisReport


class ResponseValidator:
    def validate_diagnosis(self, report: DiagnosisReport) -> ValidationResult:
        if not report.follow_up_questions and report.confidence < 0.6:
            return ValidationResult(
                passed=False,
                code="MISSING_FOLLOW_UP",
                message="Low-confidence reports should include follow-up questions.",
            )

        return ValidationResult(passed=True)
