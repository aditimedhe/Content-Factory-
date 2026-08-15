# AGENTS.md

## Purpose
This project is a travel itinerary and local guide factory built as a multi-stage pipeline. AI coding agents should use these instructions to remain aligned with the project goals while scaffolding or implementing code.

## Project overview
- The workspace currently contains planning documentation only: `sprint_breakdown.md` and `travel-itinerary-factory-agile-backlog.md`.
- The project is intended to be a Python-based pipeline that converts a travel query into a complete offline itinerary deliverable.
- The core architecture is six sequential roles:
  1. Intake / Brief generator
  2. Research / Local Scout
  3. Narrative writer
  4. Quality gate / editor
  5. Image prompt + generation
  6. Offline HTML compiler

## Key expectations for AI coding agents
- Prefer Python 3.11+ and a clean project layout with a `tests/` folder, schema validation, and a main pipeline entrypoint.
- Output artifacts should include a structured `run.json` log and a single self-contained HTML deliverable with embedded Base64 image data.
- Enforce deterministic stage handoff and strict JSON schema validation between stages.
- Implement a bounded critique loop for the Writer ↔ Editor cycle, capped at 3 revision rounds.
- Ground recommendations in verifiable source data, not hallucinated content.
- Keep markup clean and consistent for markdown-to-HTML conversion.

## Guidance for new work
- If no code exists yet, start by scaffolding the pipeline and schema files rather than writing isolated utilities.
- Use `markdown`, `json`, `datetime`, and standard Python libraries first; add third-party dependencies only when necessary.
- Favor explicit artifact files rather than hidden state in memory: `brief.json`, `run.json`, generated `.html` output, and local Base64 image storage.

## Documentation references
- `sprint_breakdown.md` — contains sprint goals, deliverables, and acceptance criteria.
- `travel-itinerary-factory-agile-backlog.md` — describes epics, user stories, and quality requirements.

## Notes for the agent
- There is no existing `AGENTS.md` or `.github/copilot-instructions.md` in this workspace, so use this file as the primary instruction source.
- If new documentation is added, link it rather than duplicating large sections here.
- When the user asks for implementation help, prioritize the core six-stage pipeline and the artifact expectations above all else.
