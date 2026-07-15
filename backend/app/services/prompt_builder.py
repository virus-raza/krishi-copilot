from pathlib import Path

from .context_builder import BuiltContext


class PromptBuilder:
    def __init__(self, prompt_dir: str) -> None:
        self.prompt_dir = Path(prompt_dir)

    def build(self, prompt_name: str, context: BuiltContext) -> tuple[str, str]:
        prompt_path = self.prompt_dir / f"{prompt_name}.md"
        if prompt_path.exists():
            template = prompt_path.read_text(encoding="utf-8")
            version = self._extract_version(template)
        else:
            template = "Generate a safe, source-grounded farming response."
            version = "unversioned"

        assembled = "\n\n".join(
            [
                template,
                f"Intent: {context.intent.name}",
                f"Language: {context.input.language}",
                f"Text: {context.input.text or ''}",
                f"Location: {context.input.metadata.get('location_name', '')}",
                f"Soil information: {context.input.metadata.get('soil_info', '')}",
                f"Weather context: {context.input.metadata.get('weather_summary', '')}",
                f"Sources available: {len(context.retrieved_sources)}",
            ]
        )
        return assembled, version

    @staticmethod
    def _extract_version(template: str) -> str:
        for line in template.splitlines():
            if line.lower().startswith("version:"):
                return line.split(":", 1)[1].strip()
        return "unversioned"
