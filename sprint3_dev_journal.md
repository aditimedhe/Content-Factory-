# Sprint 3 Dev Journal

## Goal
Implement Sprint 3: Narrative itinerary generation for the travel itinerary pipeline.

## What was built
- `content_factory/writer.py`
  - Added `create_itinerary_markdown()` to generate a structured day-by-day itinerary.
  - Added `ItineraryArtifact` dataclass for writer output.
  - Added link extraction from research markdown and natural inline hyperlink reuse.
  - Added budget, pace, and group-type contextual phrasing.
  - Created a day-by-day markdown itinerary covering each travel date.

- `tests/test_writer.py`
  - Added coverage for itinerary generation.
  - Verified output includes headers, day sections, and research hyperlinks.
  - Verified the writer rejects research artifacts that contain no links.

- `run_writer.py`
  - Added Sprint 3 CLI runner.
  - Loads `brief.json` and `research.json` payloads.
  - Produces itinerary markdown on standard output.
  - Added BOM-safe JSON loading with UTF-8 and UTF-16 support.

- `content_factory/__init__.py`
  - Exported the new writer helper functions and artifact type.

## Key implementation notes
- The sprint keeps writer output deterministic and testable by using discrete brief and research artifacts.
- The writer is intentionally simple and formulaic to ensure stable integration with later quality checks.
- Research links are reused across days to demonstrate grounded source attribution.
- The output is plain markdown so it can be converted later to HTML or passed into an editor stage.

## Issues discovered and fixed
- `run_writer.py` originally failed on `brief.json` with a BOM; the loader now supports `utf-8-sig` and `utf-16`.
- Added explicit validation to require at least one research hyperlink before writing the itinerary.

## Verification
- Manual run succeeded using the generated brief and research JSON artifacts.
- Full test suite executed successfully:
  - `python -m unittest discover -s tests`
  - Result: `OK`

## Files created or updated
- `content_factory/writer.py`
- `tests/test_writer.py`
- `run_writer.py`
- `content_factory/__init__.py`
- `sprint3_dev_journal.md`

## How to test manually
1. Generate a brief:
   ```powershell
   python run.py "I want a relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget." | Set-Content brief.json -Encoding utf8
   ```
2. Generate research:
   ```powershell
   python run_research.py brief.json | Set-Content research.json -Encoding utf8
   ```
3. Generate the itinerary:
   ```powershell
   python run_writer.py brief.json research.json
   ```
4. Optionally save the itinerary markdown:
   ```powershell
   python run_writer.py brief.json research.json | Set-Content itinerary.md -Encoding utf8
   ```

## Next steps
- Sprint 4: implement the quality gate/editor stage with structured approval and revision feedback.
- Add editor-side validation that confirms pacing, budget, and source integration.
- Add a `run.json` artifact log to capture stage inputs/outputs.
