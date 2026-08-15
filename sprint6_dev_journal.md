# Sprint 6 Dev Journal

## Goal
Implement Sprint 6: Portable deliverable compilation for the travel itinerary pipeline.

## What was built
- `content_factory/html.py`
  - Added `markdown_to_html()` to convert structured itinerary markdown into clean HTML.
  - Added safe inline markdown rendering for headings, lists, links, bold, and italics.
  - Added `compile_itinerary_html()` to assemble a full self-contained HTML page.
  - Added `make_data_uri()` to embed the hero image as a Base64 data URI.
  - Added `save_html_file()` for outputting the compiled HTML deliverable.

- `content_factory/pipeline.py`
  - Extended `run_full_pipeline()` to generate the compiled HTML from the final itinerary and image artifact.
  - Added `html_output_path` support so the pipeline can write a self-contained HTML file.
  - Added `final_html` and `html_output_path` to the run log.

- `run_pipeline.py`
  - Added `--html-output` CLI argument to save a portable offline HTML deliverable.

- `content_factory/__init__.py`
  - Exported HTML helper functions for package-level imports.

- `tests/test_pipeline.py`
  - Added verification that pipeline output includes the compiled HTML.
  - Added verification that `run_full_pipeline()` writes the HTML file when `html_output_path` is provided.

## Key implementation notes
- The HTML compiler was intentionally built with only Python standard libraries and minimal markdown rules for reliability.
- The generated HTML is styled with mobile-responsive CSS and embeds the hero image directly in `src`.
- The output is a single offline-capable `.html` file with no external assets.
- The pipeline still uses the placeholder image generator from Sprint 5, but now packages that image into the final deliverable.

## Issues discovered and fixed
- The pipeline function signature initially lacked the `html_output_path` parameter.
- A duplicate import was removed from `content_factory/pipeline.py` during cleanup.
- The new HTML compiler required safe escaping of link text and inline formatting to avoid malformed markup.

## Verification
- Manual end-to-end run succeeded:
  - `python run_pipeline.py "A relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget." --output run.json --html-output itinerary.html`
- Generated output files:
  - `run.json`
  - `itinerary.html`
- Unit tests passed:
  - `python -m unittest discover -s tests`
  - Result: `OK`

## Files created or updated
- `content_factory/html.py`
- `content_factory/pipeline.py`
- `run_pipeline.py`
- `content_factory/__init__.py`
- `tests/test_pipeline.py`
- `sprint6_dev_journal.md`

## How to test manually
1. Run from the project folder:
   ```powershell
   cd "c:\Users\aditi\OneDrive\Desktop\Short Gen AI projects\Content Factory"
   python run_pipeline.py "A relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget." --output run.json --html-output itinerary.html
   ```
2. Open `itinerary.html` in a browser.
3. Confirm the page loads without external resources and displays the embedded hero image.
4. Inspect `run.json` to verify `brief`, `research`, `drafts`, `rounds`, `image`, and `final_html` are present.

## Next steps
- Sprint 7: harden the integration, add deterministic error handling, and audit full stage handoff consistency.
- Add HTML validation or visual regression checks for the compiled deliverable.
- Replace placeholder image generation with a real external image model API.
