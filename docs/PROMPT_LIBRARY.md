# Prompt Library

Prompts will be versioned in `backend/app/prompts` once AI integration begins.

## Planned Prompt Types

- Diagnosis prompt: `backend/app/prompts/diagnosis.md`, version `diagnosis-v0.1`.
- Follow-up prompt.
- Weather advisory prompt.
- Treatment recommendation prompt.
- Translation prompt.
- Prompt injection detection prompt.
- Response validation prompt.
- Evaluation prompt.

## Rules

- Do not hardcode prompts in service logic.
- Keep prompts versioned and reviewable.
- Prefer structured JSON output contracts.
- Include safety and grounding requirements in system prompts.
