from ..guardrails.simple_validator import SimpleGuardrailValidator
from ..llm.genai_provider import GenAILLMProvider
from ..llm.provider import LLMRequest
from ..rag.keyword_retriever import KeywordRetriever
from ..rag.retriever import RetrievalRequest
from ..schemas.diagnosis import ActionPlan, DiagnosisAnalyzeResponse, DiagnosisReport
from .context_builder import ContextBuilder
from .intent import IntentDetector
from .mock_diagnosis import MockDiagnosisGenerator
from .orchestrator_contracts import OrchestratorInput
from .prompt_builder import PromptBuilder
from .response_validator import ResponseValidator


class AIOrchestrator:
    def __init__(
        self,
        rag_index_path: str,
        prompt_dir: str,
        llm_provider: GenAILLMProvider | None = None,
    ) -> None:
        self.intent_detector = IntentDetector()
        self.context_builder = ContextBuilder()
        self.prompt_builder = PromptBuilder(prompt_dir)
        self.guardrails = SimpleGuardrailValidator()
        self.response_validator = ResponseValidator()
        self.retriever = KeywordRetriever(rag_index_path)
        self.generator = MockDiagnosisGenerator()
        self.llm_provider = llm_provider

    async def analyze(self, payload: OrchestratorInput) -> DiagnosisAnalyzeResponse:
        effective_language = _detect_language(payload.text, fallback=payload.language)
        payload = payload.model_copy(update={"language": effective_language})

        input_validation = await self.guardrails.validate_input(payload.model_dump(mode="json"))
        if not input_validation.passed:
            raise ValueError(input_validation.message or "Input validation failed.")

        if _has_offensive_user_input(payload, self.guardrails):
            return DiagnosisAnalyzeResponse(
                status="safe_refusal",
                mode="guardrail_polite_skip",
                session_id=payload.session_id,
                language=payload.language,
                report=_safe_refusal_report(payload.language, payload.metadata.get("crop")),
                prompt_version="guardrail_v1",
                guardrails=["input_offensive_language_skipped", f"language:{payload.language}"],
            )

        if _has_irrelevant_user_input(payload) or _is_out_of_context(payload.text) or not _is_agriculture_relevant(payload):
            return DiagnosisAnalyzeResponse(
                status="safe_skip",
                mode="out_of_context_skip",
                session_id=payload.session_id,
                language=payload.language,
                report=_out_of_context_report(payload.language, payload.metadata.get("crop")),
                prompt_version="guardrail_v1",
                guardrails=["out_of_context_skipped", f"language:{payload.language}"],
            )

        intent = self.intent_detector.detect(payload.text, has_image=bool(payload.image_path))
        retrieved = await self.retriever.retrieve(
            RetrievalRequest(
                query=payload.text or payload.metadata.get("crop", ""),
                language=payload.language,
                top_k=3,
            )
        )
        source_payload = [item.model_dump(mode="json") for item in retrieved]
        context = self.context_builder.build(payload, intent, retrieved_sources=source_payload)
        prompt, prompt_version = self.prompt_builder.build("diagnosis", context)
        report = _localize_report(self.generator.generate(context), payload.language)
        mode = "deterministic_orchestrator_scaffold"
        status = "mocked"

        if self.llm_provider is not None:
            llm_response = await self.llm_provider.generate(
                LLMRequest(
                    prompt_name="diagnosis",
                    temperature=0.1,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You are Krishi Copilot. Return concise farmer-safe guidance. "
                                "Do not fabricate. Use the provided context and mention uncertainty. "
                                f"Respond only in {_language_name(payload.language)}. "
                                "Do not mix languages unless the user mixed languages."
                            ),
                        },
                        {
                            "role": "user",
                            "content": (
                                f"Response language: {_language_name(payload.language)}.\n\n"
                                f"{prompt}\n\nUser query:\n{payload.text or ''}"
                            ),
                        },
                    ],
                )
            )
            if llm_response.content:
                report.explanation = llm_response.content[:1500]
                status = "live"
                mode = "genai_llm_with_deterministic_report_structure"
                if _is_out_of_context(llm_response.content):
                    report = _out_of_context_report(payload.language, payload.metadata.get("crop"))
                    status = "safe_skip"
                    mode = "out_of_context_skip"

        response_validation = self.response_validator.validate_diagnosis(report)
        guardrail_messages = ["input_passed", f"language:{payload.language}"]
        if response_validation.passed:
            guardrail_messages.append("response_passed")
        else:
            guardrail_messages.append(response_validation.code or "response_warning")

        return DiagnosisAnalyzeResponse(
            status=status,
            mode=mode,
            session_id=payload.session_id,
            language=payload.language,
            report=report,
            prompt_version=prompt_version,
            guardrails=guardrail_messages,
        )


def _detect_language(text: str | None, fallback: str) -> str:
    value = text or ""
    devanagari_count = sum(1 for char in value if "\u0900" <= char <= "\u097f")
    bengali_count = sum(1 for char in value if "\u0980" <= char <= "\u09ff")
    latin_count = sum(1 for char in value.lower() if "a" <= char <= "z")

    if devanagari_count > 0 and devanagari_count >= bengali_count and devanagari_count >= latin_count:
        return "hi"
    if bengali_count > 0 and bengali_count >= devanagari_count and bengali_count >= latin_count:
        return "bn"
    if latin_count > 0 and latin_count > devanagari_count and latin_count > bengali_count:
        return "en"
    return fallback if fallback in {"en", "hi", "bn"} else "en"


def _language_name(language: str) -> str:
    return {"hi": "Hindi", "bn": "Bengali", "en": "English"}.get(language, "the user's language")


def _user_entered_values(payload: OrchestratorInput) -> list[str]:
    return [
        payload.text or "",
        payload.metadata.get("crop", ""),
        payload.metadata.get("location_name", ""),
        payload.metadata.get("soil_info", ""),
    ]


def _has_offensive_user_input(payload: OrchestratorInput, guardrails: SimpleGuardrailValidator) -> bool:
    return any(guardrails.detect_offensive_input(value) for value in _user_entered_values(payload))


def _has_irrelevant_user_input(payload: OrchestratorInput) -> bool:
    soil_info = payload.metadata.get("soil_info", "").strip()
    if soil_info and not _is_soil_context(soil_info):
        return True

    crop = payload.metadata.get("crop", "").strip()
    if crop and _is_out_of_context(crop):
        return True

    location_name = payload.metadata.get("location_name", "").strip()
    if location_name and _is_out_of_context(location_name):
        return True

    return False


def _is_soil_context(text: str) -> bool:
    normalized = text.lower()
    soil_terms = [
        "soil",
        "clay",
        "sandy",
        "loam",
        "loamy",
        "black soil",
        "red soil",
        "drainage",
        "moisture",
        "wet",
        "dry",
        "fertilizer",
        "compost",
        "manure",
        "ph",
        "nitrogen",
        "potassium",
        "phosphorus",
        "organic",
        "salinity",
        "alkaline",
        "acidic",
        "मिट्टी",
        "खाद",
        "नमी",
        "सूखी",
        "गीली",
        "मাটি",
        "সার",
        "আর্দ্রতা",
        "শুকনো",
        "ভেজা",
    ]
    return any(term in normalized for term in soil_terms)


def _safe_refusal_report(language: str, crop: str | None) -> DiagnosisReport:
    messages = {
        "hi": {
            "issue": "\u0915\u0943\u092a\u092f\u093e \u0916\u0947\u0924\u0940 \u0938\u0947 \u091c\u0941\u0921\u093c\u093e \u0938\u093e\u092b \u0938\u0935\u093e\u0932 \u092a\u0942\u091b\u0947\u0902",
            "explanation": "\u092e\u0948\u0902 \u0905\u092a\u092e\u093e\u0928\u091c\u0928\u0915 \u092f\u093e \u0905\u0938\u092d\u094d\u092f \u0936\u092c\u094d\u0926\u094b\u0902 \u092a\u0930 \u091c\u0935\u093e\u092c \u0928\u0939\u0940\u0902 \u0926\u0942\u0902\u0917\u093e\u0964 \u0915\u0943\u092a\u092f\u093e \u092b\u0938\u0932, \u0932\u0915\u094d\u0937\u0923, \u092e\u093f\u091f\u094d\u091f\u0940, \u092a\u093e\u0928\u0940 \u092f\u093e \u0915\u0940\u091f \u092a\u094d\u0930\u092c\u0902\u0927\u0928 \u0938\u0947 \u091c\u0941\u0921\u093c\u093e \u0938\u0935\u093e\u0932 \u0938\u092e\u094d\u092e\u093e\u0928\u092a\u0942\u0930\u094d\u0935\u0915 \u0932\u093f\u0916\u0947\u0902\u0964",
            "severity": "\u0932\u093e\u0917\u0942 \u0928\u0939\u0940\u0902",
            "crop": crop or "\u092b\u0938\u0932 \u0928\u093f\u0930\u094d\u0926\u093f\u0937\u094d\u091f \u0928\u0939\u0940\u0902",
        },
        "bn": {
            "issue": "\u0985\u09a8\u09c1\u0997\u09cd\u09b0\u09b9 \u0995\u09b0\u09c7 \u0995\u09c3\u09b7\u09bf \u09b8\u09ae\u09cd\u09aa\u09b0\u09cd\u0995\u09bf\u09a4 \u09aa\u09b0\u09bf\u09b7\u09cd\u0995\u09be\u09b0 \u09aa\u09cd\u09b0\u09b6\u09cd\u09a8 \u0995\u09b0\u09c1\u09a8",
            "explanation": "\u0986\u09ae\u09bf \u0985\u09aa\u09ae\u09be\u09a8\u099c\u09a8\u0995 \u09ac\u09be \u0985\u09b6\u09be\u09b2\u09c0\u09a8 \u09ad\u09be\u09b7\u09be\u09b0 \u0989\u09a4\u09cd\u09a4\u09b0 \u09a6\u09c7\u09ac \u09a8\u09be\u0964 \u09a6\u09df\u09be \u0995\u09b0\u09c7 \u09ab\u09b8\u09b2, \u09b2\u0995\u09cd\u09b7\u09a3, \u09ae\u09be\u099f\u09bf, \u09aa\u09be\u09a8\u09bf \u09ac\u09be \u09aa\u09cb\u0995\u09be \u09ac\u09cd\u09af\u09ac\u09b8\u09cd\u09a5\u09be\u09aa\u09a8\u09be \u09a8\u09bf\u09df\u09c7 \u09b8\u09ae\u09cd\u09ae\u09be\u09a8\u099c\u09a8\u0995\u09ad\u09be\u09ac\u09c7 \u09aa\u09cd\u09b0\u09b6\u09cd\u09a8 \u0995\u09b0\u09c1\u09a8\u0964",
            "severity": "\u09aa\u09cd\u09b0\u09af\u09cb\u099c\u09cd\u09af \u09a8\u09df",
            "crop": crop or "\u09ab\u09b8\u09b2 \u0989\u09b2\u09cd\u09b2\u09c7\u0996 \u0995\u09b0\u09be \u09b9\u09df\u09a8\u09bf",
        },
        "en": {
            "issue": "Please ask a clear farming question",
            "explanation": "I cannot respond to abusive or offensive wording. Please rephrase your crop, soil, water, pest, or farm-management question respectfully.",
            "severity": "not applicable",
            "crop": crop or "Crop not specified",
        },
    }
    copy = messages.get(language, messages["en"])
    return DiagnosisReport(
        crop=copy["crop"],
        detected_issue=copy["issue"],
        confidence=0.0,
        severity=copy["severity"],
        explanation=copy["explanation"],
        action_plan=ActionPlan(),
        organic_options=[],
        low_cost_options=[],
        preventive_measures=[],
        follow_up_questions=[],
        sources=[],
    )


def _out_of_context_report(language: str, crop: str | None) -> DiagnosisReport:
    messages = {
        "hi": {
            "issue": "\u0915\u0943\u092a\u092f\u093e \u0916\u0947\u0924\u0940 \u0938\u0947 \u091c\u0941\u0921\u093c\u0940 \u091c\u093e\u0928\u0915\u093e\u0930\u0940 \u0926\u0947\u0902",
            "explanation": "\u0926\u0940 \u0917\u0908 \u091c\u093e\u0928\u0915\u093e\u0930\u0940 \u092b\u0938\u0932 \u092f\u093e \u0915\u0943\u0937\u093f \u0938\u092e\u0938\u094d\u092f\u093e \u0938\u0947 \u0938\u094d\u092a\u0937\u094d\u091f \u0930\u0942\u092a \u0938\u0947 \u091c\u0941\u0921\u093c\u0940 \u0928\u0939\u0940\u0902 \u0932\u0917\u0924\u0940\u0964 \u0915\u0943\u092a\u092f\u093e \u092b\u0938\u0932, \u0932\u0915\u094d\u0937\u0923, \u092e\u093f\u091f\u094d\u091f\u0940, \u092a\u093e\u0928\u0940, \u092e\u094c\u0938\u092e \u092f\u093e \u0915\u0940\u091f \u0938\u0947 \u091c\u0941\u0921\u093c\u093e \u092a\u094d\u0930\u0936\u094d\u0928 \u0926\u0947\u0902\u0964",
            "severity": "\u0932\u093e\u0917\u0942 \u0928\u0939\u0940\u0902",
            "crop": crop or "\u092b\u0938\u0932 \u0928\u093f\u0930\u094d\u0926\u093f\u0937\u094d\u091f \u0928\u0939\u0940\u0902",
        },
        "bn": {
            "issue": "\u0985\u09a8\u09c1\u0997\u09cd\u09b0\u09b9 \u0995\u09b0\u09c7 \u0995\u09c3\u09b7\u09bf \u09b8\u09ae\u09cd\u09aa\u09b0\u09cd\u0995\u09bf\u09a4 \u09a4\u09a5\u09cd\u09af \u09a6\u09bf\u09a8",
            "explanation": "\u09a6\u09c7\u0993\u09df\u09be \u09a4\u09a5\u09cd\u09af\u099f\u09bf \u09ab\u09b8\u09b2 \u09ac\u09be \u0995\u09c3\u09b7\u09bf \u09b8\u09ae\u09b8\u09cd\u09af\u09be\u09b0 \u09b8\u0999\u09cd\u0997\u09c7 \u09b8\u09cd\u09aa\u09b7\u09cd\u099f\u09ad\u09be\u09ac\u09c7 \u09b8\u09ae\u09cd\u09aa\u09b0\u09cd\u0995\u09bf\u09a4 \u09a8\u09df\u0964 \u09a6\u09df\u09be \u0995\u09b0\u09c7 \u09ab\u09b8\u09b2, \u09b2\u0995\u09cd\u09b7\u09a3, \u09ae\u09be\u099f\u09bf, \u09aa\u09be\u09a8\u09bf, \u0986\u09ac\u09b9\u09be\u0993\u09df\u09be \u09ac\u09be \u09aa\u09cb\u0995\u09be \u09b8\u09ae\u09cd\u09aa\u09b0\u09cd\u0995\u09c7 \u09aa\u09cd\u09b0\u09b6\u09cd\u09a8 \u0995\u09b0\u09c1\u09a8\u0964",
            "severity": "\u09aa\u09cd\u09b0\u09af\u09cb\u099c\u09cd\u09af \u09a8\u09df",
            "crop": crop or "\u09ab\u09b8\u09b2 \u0989\u09b2\u09cd\u09b2\u09c7\u0996 \u0995\u09b0\u09be \u09b9\u09df\u09a8\u09bf",
        },
        "en": {
            "issue": "Please provide crop-related context",
            "explanation": "The provided image or message does not appear to relate to a crop or agricultural issue. Please share a crop, symptom, soil, water, weather, pest, or farm-management question so I can help safely.",
            "severity": "not applicable",
            "crop": crop or "Crop not specified",
        },
    }
    copy = messages.get(language, messages["en"])
    return DiagnosisReport(
        crop=copy["crop"],
        detected_issue=copy["issue"],
        confidence=0.0,
        severity=copy["severity"],
        explanation=copy["explanation"],
        action_plan=ActionPlan(),
        organic_options=[],
        low_cost_options=[],
        preventive_measures=[],
        follow_up_questions=[],
        sources=[],
    )


def _is_out_of_context(text: str | None) -> bool:
    normalized = (text or "").lower()
    if not normalized.strip():
        return False
    if "out_of_context_image" in normalized:
        return True

    negative_signals = [
        "does not depict a crop",
        "does not show a crop",
        "not a crop",
        "not related to agriculture",
        "not relate to any crop",
        "not about a crop",
        "not about farming",
        "not a farming",
        "not an agricultural",
        "no visible crop",
        "no plant",
        "seems unclear",
        "seems unrelated",
        "clarify if this is about a crop",
        "clarify if this is about crop",
        "specific farming issue",
        "cat",
        "dog",
        "person",
        "car",
        "building",
        "food plate",
    ]
    positive_signals = [
        "plant",
        "leaf",
        "leaves",
        "soil",
        "farm",
        "pest",
        "disease",
        "rice",
        "tomato",
        "potato",
        "wheat",
        "धान",
        "फसल",
        "পাতা",
        "ফসল",
        "ধান",
    ]
    return any(signal in normalized for signal in negative_signals) and not any(signal in normalized for signal in positive_signals)


def _is_agriculture_relevant(payload: OrchestratorInput) -> bool:
    if payload.image_path or payload.audio_path:
        return True

    combined = " ".join(
        [
            payload.text or "",
            payload.metadata.get("crop", ""),
            payload.metadata.get("soil_info", ""),
            payload.metadata.get("weather_summary", ""),
            payload.metadata.get("location_name", ""),
        ]
    ).lower()
    if not combined.strip():
        return False

    agriculture_terms = [
        "crop",
        "plant",
        "leaf",
        "leaves",
        "soil",
        "farm",
        "farming",
        "field",
        "pest",
        "disease",
        "fungus",
        "fertilizer",
        "irrigation",
        "water",
        "rain",
        "weather",
        "harvest",
        "yield",
        "seed",
        "rice",
        "paddy",
        "tomato",
        "potato",
        "wheat",
        "maize",
        "धान",
        "फसल",
        "पत्ती",
        "पत्तियां",
        "मिट्टी",
        "पानी",
        "कीट",
        "रोग",
        "खाद",
        "পাতা",
        "ফসল",
        "ধান",
        "মাটি",
        "পানি",
        "পোকা",
        "রোগ",
        "সার",
    ]
    return any(term in combined for term in agriculture_terms)


def _localize_report(report: DiagnosisReport, language: str) -> DiagnosisReport:
    if language == "hi":
        return _hindi_report(report)
    if language == "bn":
        return _bengali_report(report)
    return report


def _hindi_report(report: DiagnosisReport) -> DiagnosisReport:
    report.crop = report.crop if report.crop != "Unknown crop" else "\u092b\u0938\u0932 \u0928\u093f\u0930\u094d\u0926\u093f\u0937\u094d\u091f \u0928\u0939\u0940\u0902"
    report.detected_issue = _map_issue(report.detected_issue, "hi")
    report.severity = _map_severity(report.severity, "hi")
    report.explanation = _map_explanation(report.explanation, "hi")
    report.action_plan = ActionPlan(
        today=[
            "\u092a\u094d\u0930\u092d\u093e\u0935\u093f\u0924 \u092a\u0924\u094d\u0924\u093f\u092f\u094b\u0902 \u0915\u094b \u0927\u094d\u092f\u093e\u0928 \u0938\u0947 \u0926\u0947\u0916\u0947\u0902 \u0914\u0930 \u0928\u094b\u091f \u0915\u0930\u0947\u0902 \u0915\u093f \u0932\u0915\u094d\u0937\u0923 \u092a\u0941\u0930\u093e\u0928\u0940 \u092f\u093e \u0928\u0908 \u092a\u0924\u094d\u0924\u093f\u092f\u094b\u0902 \u0938\u0947 \u0936\u0941\u0930\u0942 \u0939\u0941\u090f \u0939\u0948\u0902\u0964",
            "\u0916\u093e\u0926 \u092f\u093e \u0909\u092a\u091a\u093e\u0930 \u0926\u0947\u0928\u0947 \u0938\u0947 \u092a\u0939\u0932\u0947 \u092e\u093f\u091f\u094d\u091f\u0940 \u0915\u0940 \u0928\u092e\u0940 \u091c\u093e\u0902\u091a\u0947\u0902\u0964",
        ],
        next_three_days=[
            "\u0926\u0947\u0916\u0947\u0902 \u0915\u093f \u0932\u0915\u094d\u0937\u0923 \u0906\u0938\u092a\u093e\u0938 \u0915\u0947 \u092a\u094c\u0927\u094b\u0902 \u092e\u0947\u0902 \u092b\u0948\u0932 \u0930\u0939\u0947 \u0939\u0948\u0902 \u092f\u093e \u0928\u0939\u0940\u0902\u0964",
            "\u092a\u094d\u0930\u092d\u093e\u0935\u093f\u0924 \u092a\u0924\u094d\u0924\u093f\u092f\u094b\u0902 \u0915\u0940 \u0938\u093e\u092b \u0924\u0938\u094d\u0935\u0940\u0930 \u0932\u0947\u0902 \u0924\u093e\u0915\u093f \u0906\u0917\u0947 \u092c\u0947\u0939\u0924\u0930 \u091c\u093e\u0902\u091a \u0939\u094b \u0938\u0915\u0947\u0964",
        ],
        next_week=["\u0938\u093f\u0902\u091a\u093e\u0908, \u091c\u0932 \u0928\u093f\u0915\u093e\u0938\u0940 \u0914\u0930 \u092a\u094b\u0937\u0923 \u0915\u093e\u0930\u094d\u092f\u0915\u094d\u0930\u092e \u0915\u0940 \u0938\u092e\u0940\u0915\u094d\u0937\u093e \u0915\u0930\u0947\u0902\u0964"],
        prevention=["\u0938\u094d\u0925\u093e\u0928\u0940\u092f \u0915\u0943\u0937\u093f \u0938\u0932\u093e\u0939 \u0915\u0947 \u092c\u093f\u0928\u093e \u091c\u094b\u0916\u093f\u092e \u0935\u093e\u0932\u0947 \u0930\u093e\u0938\u093e\u092f\u0928\u093f\u0915 \u0909\u092a\u091a\u093e\u0930 \u0915\u093e \u0909\u092a\u092f\u094b\u0917 \u0928 \u0915\u0930\u0947\u0902\u0964"],
    )
    report.organic_options = ["\u091c\u0939\u093e\u0902 \u0909\u092a\u092f\u0941\u0915\u094d\u0924 \u0939\u094b, \u0939\u0935\u093e \u0915\u093e \u092a\u094d\u0930\u0935\u093e\u0939 \u0938\u0941\u0927\u093e\u0930\u0947\u0902 \u0914\u0930 \u092c\u0939\u0941\u0924 \u0916\u0930\u093e\u092c \u092a\u0924\u094d\u0924\u093f\u092f\u093e\u0902 \u0939\u091f\u093e\u090f\u0902\u0964"]
    report.low_cost_options = ["\u0907\u0928\u092a\u0941\u091f \u0916\u0930\u0940\u0926\u0928\u0947 \u0938\u0947 \u092a\u0939\u0932\u0947 \u0932\u0915\u094d\u0937\u0923, \u092e\u094c\u0938\u092e \u0914\u0930 \u0916\u093e\u0926 \u0915\u093e \u0907\u0924\u093f\u0939\u093e\u0938 \u0928\u094b\u091f \u0915\u0930\u0947\u0902\u0964"]
    report.preventive_measures = ["\u0909\u091a\u094d\u091a \u091c\u094b\u0916\u093f\u092e \u0935\u093e\u0932\u0947 \u0909\u092a\u091a\u093e\u0930 \u0938\u0947 \u092a\u0939\u0932\u0947 \u0938\u094d\u0925\u093e\u0928\u0940\u092f \u0915\u0943\u0937\u093f \u0935\u093f\u0936\u0947\u0937\u091c\u094d\u091e \u0938\u0947 \u0938\u0932\u093e\u0939 \u0932\u0947\u0902\u0964"]
    report.follow_up_questions = [
        "\u092f\u0939 \u0915\u094c\u0928 \u0938\u0940 \u092b\u0938\u0932 \u0914\u0930 \u0915\u093f\u0938 \u0915\u093f\u0938\u094d\u092e \u0915\u0940 \u0939\u0948?",
        "\u0932\u0915\u094d\u0937\u0923 \u0915\u093f\u0924\u0928\u0947 \u0926\u093f\u0928\u094b\u0902 \u0938\u0947 \u0926\u093f\u0916 \u0930\u0939\u0947 \u0939\u0948\u0902?",
        "\u0939\u093e\u0932 \u092e\u0947\u0902 \u092c\u093e\u0930\u093f\u0936, \u0938\u093f\u0902\u091a\u093e\u0908 \u092f\u093e \u0916\u093e\u0926 \u0921\u093e\u0932\u0940 \u0917\u0908 \u0925\u0940 \u0915\u094d\u092f\u093e?",
    ]
    return report


def _bengali_report(report: DiagnosisReport) -> DiagnosisReport:
    report.crop = report.crop if report.crop != "Unknown crop" else "\u09ab\u09b8\u09b2 \u0989\u09b2\u09cd\u09b2\u09c7\u0996 \u0995\u09b0\u09be \u09b9\u09df\u09a8\u09bf"
    report.detected_issue = _map_issue(report.detected_issue, "bn")
    report.severity = _map_severity(report.severity, "bn")
    report.explanation = _map_explanation(report.explanation, "bn")
    report.action_plan = ActionPlan(
        today=[
            "\u0986\u0995\u09cd\u09b0\u09be\u09a8\u09cd\u09a4 \u09aa\u09be\u09a4\u09be \u09ad\u09be\u09b2\u09cb\u09ad\u09be\u09ac\u09c7 \u09a6\u09c7\u0996\u09c1\u09a8 \u098f\u09ac\u0982 \u09b2\u0995\u09cd\u09b7\u09a3 \u09aa\u09c1\u09b0\u09cb\u09a8\u09cb \u09a8\u09be \u09a8\u09a4\u09c1\u09a8 \u09aa\u09be\u09a4\u09be\u09df \u09b6\u09c1\u09b0\u09c1 \u09b9\u09df\u09c7\u099b\u09c7 \u09a4\u09be \u09b2\u09bf\u0996\u09c7 \u09b0\u09be\u0996\u09c1\u09a8\u0964",
            "\u09b8\u09be\u09b0 \u09ac\u09be \u099a\u09bf\u0995\u09bf\u09ce\u09b8\u09be \u09a6\u09c7\u0993\u09df\u09be\u09b0 \u0986\u0997\u09c7 \u09ae\u09be\u099f\u09bf\u09b0 \u0986\u09b0\u09cd\u09a6\u09cd\u09b0\u09a4\u09be \u09aa\u09b0\u09c0\u0995\u09cd\u09b7\u09be \u0995\u09b0\u09c1\u09a8\u0964",
        ],
        next_three_days=[
            "\u09b2\u0995\u09cd\u09b7\u09a3 \u09aa\u09be\u09b6\u09c7\u09b0 \u0997\u09be\u099b\u09c7 \u099b\u09dc\u09be\u099a\u09cd\u099b\u09c7 \u0995\u09bf \u09a8\u09be \u09b2\u0995\u09cd\u09b7\u09cd\u09af \u0995\u09b0\u09c1\u09a8\u0964",
            "\u0986\u0995\u09cd\u09b0\u09be\u09a8\u09cd\u09a4 \u09aa\u09be\u09a4\u09be\u09b0 \u09aa\u09b0\u09bf\u09b7\u09cd\u0995\u09be\u09b0 \u099b\u09ac\u09bf \u09a4\u09c1\u09b2\u09c1\u09a8 \u09af\u09be\u09a4\u09c7 \u09aa\u09b0\u09c7 \u09ad\u09be\u09b2\u09cb\u09ad\u09be\u09ac\u09c7 \u09ac\u09bf\u09b6\u09cd\u09b2\u09c7\u09b7\u09a3 \u0995\u09b0\u09be \u09af\u09be\u09df\u0964",
        ],
        next_week=["\u09b8\u09c7\u099a, \u09aa\u09be\u09a8\u09bf \u09a8\u09bf\u09b7\u09cd\u0995\u09be\u09b6\u09a8 \u098f\u09ac\u0982 \u09aa\u09c1\u09b7\u09cd\u099f\u09bf \u09ac\u09cd\u09af\u09ac\u09b8\u09cd\u09a5\u09be\u09aa\u09a8\u09be \u09aa\u09b0\u09cd\u09af\u09be\u09b2\u09cb\u099a\u09a8\u09be \u0995\u09b0\u09c1\u09a8\u0964"],
        prevention=["\u09b8\u09cd\u09a5\u09be\u09a8\u09c0\u09df \u0995\u09c3\u09b7\u09bf \u09aa\u09b0\u09be\u09ae\u09b0\u09cd\u09b6 \u099b\u09be\u09dc\u09be \u099d\u09c1\u0981\u0995\u09bf\u09aa\u09c2\u09b0\u09cd\u09a3 \u09b0\u09be\u09b8\u09be\u09df\u09a8\u09bf\u0995 \u099a\u09bf\u0995\u09bf\u09ce\u09b8\u09be \u09ac\u09cd\u09af\u09ac\u09b9\u09be\u09b0 \u0995\u09b0\u09ac\u09c7\u09a8 \u09a8\u09be\u0964"],
    )
    report.organic_options = ["\u09aa\u09cd\u09b0\u09df\u09cb\u099c\u09a8\u09c7 \u09ac\u09be\u09a4\u09be\u09b8 \u099a\u09b2\u09be\u099a\u09b2 \u0989\u09a8\u09cd\u09a8\u09a4 \u0995\u09b0\u09c1\u09a8 \u098f\u09ac\u0982 \u09ac\u09c7\u09b6\u09bf \u0995\u09cd\u09b7\u09a4\u09bf\u0997\u09cd\u09b0\u09b8\u09cd\u09a4 \u09aa\u09be\u09a4\u09be \u09b8\u09b0\u09be\u09a8\u0964"]
    report.low_cost_options = ["\u0995\u09cb\u09a8\u09cb \u0989\u09aa\u0995\u09b0\u09a3 \u0995\u09c7\u09a8\u09be\u09b0 \u0986\u0997\u09c7 \u09b2\u0995\u09cd\u09b7\u09a3, \u0986\u09ac\u09b9\u09be\u0993\u09df\u09be \u098f\u09ac\u0982 \u09b8\u09be\u09b0 \u09ac\u09cd\u09af\u09ac\u09b9\u09be\u09b0\u09c7\u09b0 \u0987\u09a4\u09bf\u09b9\u09be\u09b8 \u09b2\u09bf\u0996\u09c7 \u09b0\u09be\u0996\u09c1\u09a8\u0964"]
    report.preventive_measures = ["\u0989\u099a\u09cd\u099a \u099d\u09c1\u0981\u0995\u09bf\u09b0 \u099a\u09bf\u0995\u09bf\u09ce\u09b8\u09be\u09b0 \u0986\u0997\u09c7 \u09b8\u09cd\u09a5\u09be\u09a8\u09c0\u09df \u0995\u09c3\u09b7\u09bf \u09ac\u09bf\u09b6\u09c7\u09b7\u099c\u09cd\u099e\u09c7\u09b0 \u09aa\u09b0\u09be\u09ae\u09b0\u09cd\u09b6 \u09a8\u09bf\u09a8\u0964"]
    report.follow_up_questions = [
        "\u098f\u099f\u09bf \u0995\u09cb\u09a8 \u09ab\u09b8\u09b2 \u098f\u09ac\u0982 \u0995\u09cb\u09a8 \u099c\u09be\u09a4?",
        "\u09b2\u0995\u09cd\u09b7\u09a3 \u0995\u09a4 \u09a6\u09bf\u09a8 \u09a7\u09b0\u09c7 \u09a6\u09c7\u0996\u09be \u09af\u09be\u099a\u09cd\u099b\u09c7?",
        "\u09b8\u09ae\u09cd\u09aa\u09cd\u09b0\u09a4\u09bf \u09ac\u09c3\u09b7\u09cd\u099f\u09bf, \u09b8\u09c7\u099a \u09ac\u09be \u09b8\u09be\u09b0 \u09a6\u09c7\u0993\u09df\u09be \u09b9\u09df\u09c7\u099b\u09bf\u09b2 \u0995\u09bf?",
    ]
    return report


def _map_issue(issue: str, language: str) -> str:
    mapping = {
        "hi": {
            "Possible leaf yellowing stress": "\u092a\u0924\u094d\u0924\u093f\u092f\u094b\u0902 \u0915\u0947 \u092a\u0940\u0932\u0947\u092a\u0928 \u0915\u093e \u0938\u0902\u092d\u093e\u0935\u093f\u0924 \u0924\u0928\u093e\u0935",
            "Needs more crop context": "\u092b\u0938\u0932 \u0915\u0940 \u0905\u0927\u093f\u0915 \u091c\u093e\u0928\u0915\u093e\u0930\u0940 \u091a\u093e\u0939\u093f\u090f",
        },
        "bn": {
            "Possible leaf yellowing stress": "\u09aa\u09be\u09a4\u09be \u09b9\u09b2\u09c1\u09a6 \u09b9\u0993\u09df\u09be\u09b0 \u09b8\u09ae\u09cd\u09ad\u09be\u09ac\u09cd\u09af \u099a\u09be\u09aa",
            "Needs more crop context": "\u09ab\u09b8\u09b2 \u09b8\u09ae\u09cd\u09aa\u09b0\u09cd\u0995\u09c7 \u0986\u09b0\u0993 \u09a4\u09a5\u09cd\u09af \u09aa\u09cd\u09b0\u09df\u09cb\u099c\u09a8",
        },
    }
    return mapping.get(language, {}).get(issue, issue)


def _map_severity(severity: str, language: str) -> str:
    mapping = {
        "hi": {"medium": "\u092e\u0927\u094d\u092f\u092e", "unknown": "\u0905\u091c\u094d\u091e\u093e\u0924"},
        "bn": {"medium": "\u09ae\u09be\u099d\u09be\u09b0\u09bf", "unknown": "\u0985\u099c\u09be\u09a8\u09be"},
    }
    return mapping.get(language, {}).get(severity, severity)


def _map_explanation(explanation: str, language: str) -> str:
    yellow = "yellowing" in explanation.lower()
    if language == "hi":
        if yellow:
            return "\u0906\u092a\u0915\u0947 \u0935\u093f\u0935\u0930\u0923 \u092e\u0947\u0902 \u092a\u0924\u094d\u0924\u093f\u092f\u094b\u0902 \u0915\u0947 \u092a\u0940\u0932\u0947\u092a\u0928 \u0915\u093e \u0938\u0902\u0915\u0947\u0924 \u0939\u0948\u0964 \u092f\u0939 \u092a\u094b\u0937\u0915 \u0924\u0924\u094d\u0935 \u0915\u0940 \u0915\u092e\u0940, \u092a\u093e\u0928\u0940 \u0915\u0940 \u0938\u092e\u0938\u094d\u092f\u093e, \u0915\u0940\u091f \u0926\u092c\u093e\u0935 \u092f\u093e \u0930\u094b\u0917 \u0938\u0947 \u091c\u0941\u0921\u093c\u093e \u0939\u094b \u0938\u0915\u0924\u093e \u0939\u0948\u0964 \u0915\u0943\u092a\u092f\u093e \u0916\u0947\u0924 \u0915\u0940 \u0938\u094d\u0925\u093f\u0924\u093f \u0914\u0930 \u0932\u0915\u094d\u0937\u0923\u094b\u0902 \u0915\u0940 \u092a\u0941\u0937\u094d\u091f\u093f \u0915\u0930\u0947\u0902\u0964"
        return "\u092e\u094c\u091c\u0942\u0926\u093e \u091c\u093e\u0928\u0915\u093e\u0930\u0940 \u092a\u0915\u094d\u0915\u0947 \u0928\u093f\u0926\u093e\u0928 \u0915\u0947 \u0932\u093f\u090f \u092a\u0930\u094d\u092f\u093e\u092a\u094d\u0924 \u0928\u0939\u0940\u0902 \u0939\u0948\u0964 \u0915\u0943\u092a\u092f\u093e \u092b\u0938\u0932, \u0932\u0915\u094d\u0937\u0923, \u0905\u0935\u0927\u093f \u0914\u0930 \u0916\u0947\u0924 \u0915\u0940 \u0938\u094d\u0925\u093f\u0924\u093f \u0915\u0947 \u092c\u093e\u0930\u0947 \u092e\u0947\u0902 \u0905\u0927\u093f\u0915 \u091c\u093e\u0928\u0915\u093e\u0930\u0940 \u0926\u0947\u0902\u0964"
    if language == "bn":
        if yellow:
            return "\u0986\u09aa\u09a8\u09be\u09b0 \u09ac\u09b0\u09cd\u09a3\u09a8\u09be\u09df \u09aa\u09be\u09a4\u09be\u09b0 \u09b9\u09b2\u09c1\u09a6 \u09b9\u0993\u09df\u09be\u09b0 \u09b2\u0995\u09cd\u09b7\u09a3 \u0986\u099b\u09c7\u0964 \u098f\u099f\u09bf \u09aa\u09c1\u09b7\u09cd\u099f\u09bf\u09b0 \u0998\u09be\u099f\u09a4\u09bf, \u09aa\u09be\u09a8\u09bf\u09b0 \u09b8\u09ae\u09b8\u09cd\u09af\u09be, \u09aa\u09cb\u0995\u09be\u09ae\u09be\u0995\u09dc\u09c7\u09b0 \u099a\u09be\u09aa \u09ac\u09be \u09b0\u09cb\u0997\u09c7\u09b0 \u09b8\u0999\u09cd\u0997\u09c7 \u09af\u09c1\u0995\u09cd\u09a4 \u09b9\u09a4\u09c7 \u09aa\u09be\u09b0\u09c7\u0964 \u09a6\u09df\u09be \u0995\u09b0\u09c7 \u09ae\u09be\u09a0\u09c7\u09b0 \u0985\u09ac\u09b8\u09cd\u09a5\u09be \u0993 \u09b2\u0995\u09cd\u09b7\u09a3 \u09a8\u09bf\u09b6\u09cd\u099a\u09bf\u09a4 \u0995\u09b0\u09c1\u09a8\u0964"
        return "\u09ac\u09b0\u09cd\u09a4\u09ae\u09be\u09a8 \u09a4\u09a5\u09cd\u09af \u09a8\u09bf\u09b6\u09cd\u099a\u09bf\u09a4 \u09b0\u09cb\u0997 \u09a8\u09bf\u09b0\u09cd\u09a3\u09df\u09c7\u09b0 \u099c\u09a8\u09cd\u09af \u09af\u09a5\u09c7\u09b7\u09cd\u099f \u09a8\u09df\u0964 \u0985\u09a8\u09c1\u0997\u09cd\u09b0\u09b9 \u0995\u09b0\u09c7 \u09ab\u09b8\u09b2, \u09b2\u0995\u09cd\u09b7\u09a3, \u09b8\u09ae\u09df\u0995\u09be\u09b2 \u098f\u09ac\u0982 \u09ae\u09be\u09a0\u09c7\u09b0 \u0985\u09ac\u09b8\u09cd\u09a5\u09be\u09b0 \u09ac\u09bf\u09b8\u09cd\u09a4\u09be\u09b0\u09bf\u09a4 \u099c\u09be\u09a8\u09be\u09a8\u0964"
    return explanation
