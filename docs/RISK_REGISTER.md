# Risk Register

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Model availability differs from configured names | High | Keep model IDs in `models.yaml` and validate credentials before integration. |
| Unsafe agricultural recommendations | High | Use source grounding, confidence thresholds, and expert fallback messaging. |
| RAG source quality is weak | High | Curate documents and include metadata before ingestion. |
| Mobile UI becomes too complex | Medium | Prioritize guided workflows and reusable components. |
| Multilingual quality varies | Medium | Validate translations with native speakers or trusted review data. |
| Hackathon scope creep | Medium | Keep MVP focused and defer future features. |
