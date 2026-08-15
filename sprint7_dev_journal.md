# Sprint 7 Dev Journal

## Goal
Implement Sprint 7: End-to-end integration, reliability, and pipeline hardening.

## What was built
- `content_factory/pipeline.py`
  - Added deterministic stage validation for brief, research, itinerary, image, and HTML outputs.
  - Added structured error capture in `run_log["errors"]` for every pipeline stage.
  - Added `pipeline_started_at` and `pipeline_completed_at` timestamps.
  - Added `max_revisions` tracking and passed it through the editor review loop.
  - Added module-level helper validation functions for each artifact shape.
  - Refactored the review loop into `_run_editor_review_loop()` for a single controller.

- `run_pipeline.py`
  - Added CLI `--max-revisions` support so users can adjust the review cap at runtime.

- `tests/test_pipeline.py`
  - Extended the pipe test to assert start/end timestamps and error-aware final status.

## Key implementation notes
- The pipeline now fails gracefully at the earliest invalid stage and logs staged error details instead of raising unhandled exceptions.
- The review loop is capped and deterministic, with exact revision round history stored in `run_log["rounds"]`.
- Added explicit validation for the final HTML output to ensure it begins with a valid `<!DOCTYPE html>` document.
- The pipeline remains consistent with existing sprint outputs while adding stronger observability.

## Issues discovered and fixed
- The pipeline previously omitted a revision cap parameter from the CLI and pipeline entrypoint.
- A datetime deprecation warning was fixed by using timezone-aware UTC timestamps.
- The pipeline was updated to support a clean error state rather than crashing on validation failures.

## Verification
- Manual end-to-end run succeeded:
  - `python run_pipeline.py "A relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget." --output run.json --html-output itinerary.html --max-revisions 3`
- Generated output files:
  - `run.json`
  - `itinerary.html`
- Unit tests passed:
  - `python -m unittest discover -s tests`
  - Result: `OK`

## Files created or updated
- `content_factory/pipeline.py`
- `run_pipeline.py`
- `tests/test_pipeline.py`
- `sprint7_dev_journal.md`

## How to test manually
1. Run from the project folder:
   ```powershell
   cd "c:\Users\aditi\OneDrive\Desktop\Short Gen AI projects\Content Factory"
   python run_pipeline.py "A relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget." --output run.json --html-output itinerary.html --max-revisions 3
   ```
2. Confirm that `run.json` contains:
   - `pipeline_started_at`
   - `pipeline_completed_at`
   - `errors` (empty or populated if there were stage failures)
   - `max_revisions`
   - `drafts`, `rounds`, `image`, `final_html`
3. Open `itinerary.html` in a browser to verify the offline deliverable.

## Next steps
- Sprint 8: QA, edge cases, and release polish.
- Add schema validation for `run.json` and more robust error classification.
- Add optional real search provider support to replace the mock research stage.
