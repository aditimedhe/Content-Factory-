# Sprint 2 Dev Journal

## Goal
Implement Sprint 2: Real-world research and grounding for the travel itinerary pipeline.

## What was built
- `content_factory/research.py`
  - Added `ResearchResult` and `ResearchArtifact` dataclasses.
  - Added `SearchProvider` protocol to support real or mock search providers.
  - Added `MockSearchProvider` for deterministic offline testing.
  - Implemented `build_research_query(brief)` to construct a search query from a validated brief.
  - Implemented `create_research_artifact(brief, search_provider, num_results)` to produce a markdown research artifact and URL list.

- `tests/test_research.py`
  - Added tests for query construction, mock provider output, and empty-result handling.

- `run_research.py`
  - Added a CLI runner for Sprint 2.
  - Loads a validated `brief` JSON file.
  - Produces research output containing `research_markdown` and `source_urls`.
  - Handles UTF-16 and UTF-8 BOM-encoded brief files.

- `content_factory/__init__.py`
  - Exported the new research helpers and mock provider for package-level imports.

## Key implementation notes
- Sprint 2 currently uses a local mock provider rather than a live search API.
- The mock provider returns realistic sample markdown bullets with inline links.
- The research artifact is intentionally kept as a discrete artifact separate from the itinerary writer.
- The runner is designed for easy replacement with a real web-search provider later.

## Issues discovered and fixed
- `brief.json` files generated via PowerShell redirection may be saved as UTF-16.
- Added `load_json_file()` in `run_research.py` to support `utf-8-sig` and `utf-16` encodings.

## Verification
- Manual runner test with `brief.json` succeeded.
- Full test suite executed successfully:
  - `python -m unittest discover -s tests`
  - Result: `OK`

## Files created or updated
- `content_factory/research.py`
- `tests/test_research.py`
- `run_research.py`
- `content_factory/__init__.py`
- `sprint2_dev_journal.md`

## How to test manually
1. Generate a brief with Sprint 1:
   ```powershell
   python run.py "I want a relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget." | Set-Content brief.json -Encoding utf8
   ```
2. Run Sprint 2 research:
   ```powershell
   python run_research.py brief.json
   ```
3. Save the research output if needed:
   ```powershell
   python run_research.py brief.json | Set-Content research.json -Encoding utf8
   ```

## Next steps
- Sprint 3: implement the itinerary writer to consume the brief and research artifact and produce a structured markdown itinerary.
- Replace `MockSearchProvider` with a real search-enabled provider for live grounding.
- Add schema validation for the research artifact contract.
