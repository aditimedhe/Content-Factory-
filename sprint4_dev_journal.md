# Sprint 4 Dev Journal

## Goal
Implement Sprint 4: Automated quality gate, itinerary auditing, and the Writer ↔ Editor critique loop.

## What was built
- `content_factory/editor.py`
  - Added `validate_itinerary()` for structured itinerary review.
  - Added `EditorVerdict` with `approved` and `feedback` fields.
  - Implemented checks for:
    - correct day count vs. travel dates
    - at least 3 inline hyperlinks
    - budget consistency with the requested tier
    - pace consistency with the requested pace
    - daily workload realism to avoid overly busy plans

- `content_factory/pipeline.py`
  - Added `run_full_pipeline()` combining intake, research, writer, and editor.
  - Added a bounded critique loop capped at 3 revision rounds.
  - Added run log structure with `brief`, `research`, `drafts`, `rounds`, and `final_status`.
  - Added JSON load/save helpers for pipeline artifact persistence.

- `tests/test_editor.py`
  - Verified editor approval for a valid itinerary.
  - Verified rejection for missing day sections.
  - Verified rejection for missing inline links.

- `tests/test_pipeline.py`
  - Verified end-to-end pipeline shape and final status values.

- `run_pipeline.py`
  - Added CLI entrypoint for the full Sprint 4 pipeline.
  - Supports optional `--output` to save the run log as JSON.

- `content_factory/__init__.py`
  - Exported editor and pipeline helpers for package-level imports.

## Key implementation notes
- The editor is intentionally rule-based to keep the audit deterministic.
- The critique loop regenerates the itinerary up to 3 times before marking `failed`.
- The pipeline uses `MockSearchProvider` for research grounding in this sprint.
- `run_pipeline.py` prints the full run log so the user can inspect all stages.

## Issues discovered and fixed
- No issues were encountered during implementation beyond expected integration coordination.
- The editor and pipeline were aligned to ensure consistent `brief` and `research` artifact shapes.

## Verification
- Manual end-to-end command succeeded:
  - `python run_pipeline.py "I want a relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget."`
- Unit tests passed:
  - `python -m unittest discover -s tests`
  - Result: `OK`

## Files created or updated
- `content_factory/editor.py`
- `content_factory/pipeline.py`
- `tests/test_editor.py`
- `tests/test_pipeline.py`
- `run_pipeline.py`
- `sprint4_dev_journal.md`

## How to test manually
1. Open PowerShell.
2. Change to the project folder:
   ```powershell
   cd "c:\Users\aditi\OneDrive\Desktop\Short Gen AI projects\Content Factory"
   ```
3. Run the full pipeline:
   ```powershell
   python run_pipeline.py "I want a relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget."
   ```
4. Optionally save the run log:
   ```powershell
   python run_pipeline.py "I want a relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget." --output run.json
   ```

## Next steps
- Sprint 5: implement visual scene prompt generation and Base64 image creation.
- Add a real search provider to replace the mock research component.
- Add `run.json` schema validation and better stage failure handling.
