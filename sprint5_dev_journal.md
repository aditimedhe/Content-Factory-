# Sprint 5 Dev Journal

## Goal
Implement Sprint 5: Visual asset generation for the travel itinerary pipeline.

## What was built
- `content_factory/image.py`
  - Added `generate_scene_prompt()` to derive a visual prompt from itinerary markdown.
  - Added `create_placeholder_png()` to produce a deterministic placeholder PNG image.
  - Added `create_image_base64()` to encode the placeholder image as Base64.
  - Added `create_image_artifact()` to produce a complete image artifact with prompt, Base64 image, and MIME type.

- `tests/test_image.py`
  - Added coverage for scene prompt generation.
  - Added coverage for image artifact creation and Base64 validation.

- `run_image.py`
  - Added a CLI runner for Sprint 5.
  - Loads `brief.json` and `research.json` payloads.
  - Produces `image_artifact.json` containing the image prompt, Base64 image, and MIME type.
  - Handles UTF-8 BOM and UTF-16 encoded JSON from PowerShell redirection.

- `content_factory/pipeline.py`
  - Integrated image artifact generation into `run_full_pipeline()` when the itinerary is approved.
  - Added `run_log["image"]` for approved pipeline runs.

- `content_factory/__init__.py`
  - Exported the image helper functions for package-level imports.

## Key implementation notes
- The image stage is designed as a placeholder until a real image generation API is integrated.
- The scene prompt is generated from itinerary content and scrubbed of instruction-style verbs.
- The placeholder PNG generator uses deterministic gradients so the output is consistent and valid.
- The pipeline now produces a complete image artifact only after the editor approves the itinerary.

## Issues discovered and fixed
- `run_image.py` initially failed when reading `brief.json` encoded with a UTF-8 BOM.
- Added BOM-safe JSON loading in `run_image.py` to avoid common PowerShell output issues.

## Verification
- Manual run succeeded:
  - `python run_image.py brief.json research.json image_artifact.json`
- The run created `image_artifact.json` successfully.
- Full tests passed:
  - `python -m unittest discover -s tests`
  - Result: `OK`

## Files created or updated
- `content_factory/image.py`
- `tests/test_image.py`
- `run_image.py`
- `content_factory/pipeline.py`
- `content_factory/__init__.py`
- `sprint5_dev_journal.md`

## How to test manually
1. Ensure `brief.json` and `research.json` exist.
2. Run the image stage:
   ```powershell
   python run_image.py brief.json research.json image_artifact.json
   ```
3. Confirm `image_artifact.json` contains:
   - `image_prompt`
   - `image_base64`
   - `image_mime_type`

## Next steps
- Sprint 6: compile the markdown itinerary and image into a self-contained HTML deliverable.
- Replace the placeholder PNG with a real image generation API.
- Add an image artifact schema for better validation and output guarantees.
