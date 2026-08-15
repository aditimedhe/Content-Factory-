# Sprint 1 Dev Journal

## Goal
Implement Sprint 1: Conversational intake and brief generation for the travel itinerary pipeline.

## What was built
- `content_factory/schemas.py`
  - Added `Brief` dataclass with strict field validation and conversion methods.
  - Added `ValidationError` for schema violations.

- `content_factory/intake.py`
  - Implemented `generate_clarifying_questions()` for missing intake fields.
  - Implemented `build_brief()` to produce a validated `Brief` from raw query + answers.
  - Implemented `validate_brief_payload()` for payload validation.
  - Added lightweight extraction logic for:
    - destination
    - travel dates
    - budget tier
    - group type
    - pace

- `content_factory/__init__.py`
  - Exported public intake API members for package import convenience.

- `run.py`
  - Added a CLI entrypoint to run the Sprint 1 intake flow.
  - Supports non-interactive question listing and interactive follow-up.

- `tests/test_intake.py`
  - Added unit tests for question generation, brief building, and payload validation.

## Key implementation notes
- Focused on Python standard library only; no external dependencies were added.
- Enforced a strict schema for the brief to make downstream stages reliable.
- Implemented a bounded extraction strategy rather than a full natural language parser.
- Added robust date parsing for phrases like `April 10 to April 15 2026`.

## Issues discovered and fixed
- Date parsing logic incorrectly extracted groups from regex matches; fixed the `_parse_date_range()` group handling.
- Destination extraction was too strict and failed on queries containing `from`; updated regex terminators.
- Budget extraction matched generic terms before specific phrases; updated extraction to prefer longer token matches.

## Verification
- Manual run with a complete query succeeded and produced valid `brief` JSON.
- Unit tests were executed successfully:
  - `python -m unittest discover -s tests`
  - Result: `OK`

## Files created
- `content_factory/__init__.py`
- `content_factory/schemas.py`
- `content_factory/intake.py`
- `run.py`
- `tests/test_intake.py`
- `sprint1_dev_journal.md`

## How to test manually
1. Run a complete intake query:
   ```powershell
   python run.py "I want a relaxed family trip to Kyoto from April 10 to April 15 2026 with a mid-tier budget."
   ```
2. Run an incomplete query to inspect clarifying questions:
   ```powershell
   python run.py "I want a trip to Lisbon."
   ```
3. Use interactive mode to answer missing fields:
   ```powershell
   python run.py "I want a trip to Lisbon." --interactive
   ```
4. Run the unit tests:
   ```powershell
   python -m unittest discover -s tests
   ```

## Next steps
- Sprint 2: implement the research stage with a grounded markdown research artifact and source attribution.
- Add schema files or JSON schema validation helpers for the full pipeline contract.
- Add more coverage for edge cases in date parsing and query extraction.
