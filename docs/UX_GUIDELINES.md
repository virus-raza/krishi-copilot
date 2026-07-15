# UX Guidelines

Krishi Copilot should feel like a calm, premium farming assistant rather than a generic AI chat app.

## Design Direction

- Mobile first.
- Touch-friendly controls.
- Large readable text.
- Restrained nature-inspired palette.
- Clear cards for reports and actions.
- Subtle motion only.

## Key Screens

- Home dashboard with weather, tips, primary actions, recent diagnosis, and suggested questions.
- Guided diagnosis flow for image, voice, text, crop context, and report.
- History screen for diagnosis sessions.
- Feedback prompts after completed reports.

## Current Frontend Foundation

- Bottom navigation supports Home, History, Ask AI, Insights, and Profile.
- Home includes primary action cards for Scan Crop, Voice, and Ask AI.
- Empty states guide users without exposing technical errors.
- Reusable dashboard components should be extended rather than duplicated.
- The Ask AI screen now behaves as a guided diagnosis form.
- The diagnosis report is rendered as structured cards, not a chat transcript.
- History is connected to backend session metadata.

## Accessibility

- Color cannot be the only indicator.
- All actions need clear labels.
- Buttons must be easy to tap.
- Text must remain readable in English, Hindi, and Bengali.
