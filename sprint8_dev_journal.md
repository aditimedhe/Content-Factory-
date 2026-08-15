# Sprint 8 Dev Journal

## Goal
Implement Sprint 8: QA, edge cases, and release polish for the travel itinerary pipeline.

## What was built
- `content_factory/schemas.py`
  - Added `validate_run_log()` to enforce a strict `run.json` schema.
  - Added timestamp parsing and final status validation for run logs.

- `content_factory/__init__.py`
  - Exported `validate_run_log` so the package exposes run-log validation for consumers and tests.

- `tests/test_pipeline.py`
  - Added edge-case coverage for:
    - no search results in the research stage
    - a failed critique loop with 0 approvals after the max revision count
    - image generation failure triggering a graceful pipeline error
  - Added validation of the final `run.json` shape using `validate_run_log()`.

- `content_factory/pipeline.py`
  - Added test hooks to inject a custom search provider, itinerary creator, and image creator.
  - Retained error handling to ensure the pipeline returns a clean `run.json` even when a stage fails.
  - Ensured failed critique loops stop cleanly with `final_status = "failed"` instead of propagating as an error.

## Key implementation notes
- The pipeline now supports stronger regression testing through injectable stage providers.
- `run.json` is now schema-validated in tests, improving release-ready observability.
- Error conditions are classified and logged in `run_log["errors"]` while still returning a valid log artifact.
- The pipeline remains backwards compatible with previous CLI usage and artifacts.

## Issues discovered and fixed
- `run_full_pipeline()` previously treated a failed critique loop as a pipeline error in some cases; this now returns `failed` correctly.
- A new run-log schema helper exposed a gap in auditory pipeline validation that is now covered by tests.

## Verification
- Manual end-to-end command succeeded:
  - `python run_pipeline.py "A relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget." --output run.json --html-output itinerary.html --max-revisions 3`
- Unit test pass:
  - `python -m unittest discover -s tests`
  - Result: `OK`

## Files created or updated
- `content_factory/schemas.py`
- `content_factory/__init__.py`
- `content_factory/pipeline.py`
- `tests/test_pipeline.py`
- `sprint8_dev_journal.md`

## How to test manually
1. Run the full pipeline from the project folder:
   ```powershell
   cd "c:\Users\aditi\OneDrive\Desktop\Short Gen AI projects\Content Factory"
   python run_pipeline.py "A relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget." --output run.json --html-output itinerary.html --max-revisions 3
   ```
2. Open `itinerary.html` to verify the offline entregable.
3. Validate `run.json` contains:
   - `pipeline_started_at`
   - `pipeline_completed_at`
   - `rounds`
   - `errors`
   - `final_status`
   - `max_revisions`
4. Optionally run:
   ```powershell
   python -m unittest discover -s tests
   ```

## Next steps
- Add a release-ready README and architecture diagram.
- Polish sample outputs and package the final demo deliverable.
- Replace the placeholder image stage with a real image generation API.
