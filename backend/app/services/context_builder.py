from pydantic import BaseModel, Field

from .intent import IntentResult
from .orchestrator_contracts import OrchestratorInput


class BuiltContext(BaseModel):
    input: OrchestratorInput
    intent: IntentResult
    retrieved_sources: list[dict] = Field(default_factory=list)
    memory: list[dict] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class ContextBuilder:
    def build(
        self,
        orchestrator_input: OrchestratorInput,
        intent: IntentResult,
        retrieved_sources: list[dict] | None = None,
        memory: list[dict] | None = None,
    ) -> BuiltContext:
        warnings: list[str] = []
        if not orchestrator_input.text and not orchestrator_input.image_path:
            warnings.append("No text or image input was provided.")

        return BuiltContext(
            input=orchestrator_input,
            intent=intent,
            retrieved_sources=retrieved_sources or [],
            memory=memory or [],
            warnings=warnings,
        )
