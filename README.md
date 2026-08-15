# 🧳 Content Factory — Personalized Travel Itinerary & Local Guide Factory

An automated, multi-stage content pipeline that turns a raw travel query (*"5 days in Kyoto, mid-tier budget, couple, relaxed pace"*) into a fact-checked, logistically-sound, fully offline **HTML travel itinerary** — complete with a generated hero image and a full JSON execution log.

The project is built around a deterministic **six-role AI pipeline**, where each role is a small, independently-testable Python module and the output of one stage becomes the validated input of the next.

---

## ✨ Why this exists

Most LLM-generated travel plans suffer from two recurring problems:

- **Hallucinated recommendations** — restaurants, tours, or landmarks that don't actually exist.
- **Stale local knowledge** — suggesting a museum that's closed for renovation or a restaurant that shut down last year.

Content Factory addresses both by enforcing a **deterministic prompt-chain architecture**: every stage has a strict schema contract, research is grounded before writing happens, and a dedicated quality-gate stage audits the itinerary (logistics, budget/pace fit, hyperlink quality) before anything is compiled into a deliverable — looping back to the writer with feedback if it fails, up to a capped number of revision rounds.

---

## 🏗️ The Six-Role Pipeline

| # | Role | Persona | Input → Output |
|---|------|---------|-----------------|
| 1 | **Intake** | The Luxury Concierge | Raw query → up to 3 clarifying questions → structured `Brief` (destination, dates, budget tier, group type, pace) |
| 2 | **Research** | The Local Scout | `Brief` → web-grounded markdown bullets with real inline hyperlinks (events, closures, trending spots) |
| 3 | **Writer** | The Narrative Travel Writer | `Brief` + research → day-by-day narrative markdown itinerary, weaving in ≥3 sourced hyperlinks |
| 4 | **Editor** | The Logistician & Route Auditor | Draft itinerary + `Brief` → strict JSON verdict `{"approved": bool, "feedback": str}`; failed drafts loop back to the Writer (capped at 3 rounds) |
| 5 | **Image** | The Travel Photographer | Approved itinerary → scene prompt → generated hero image, embedded as Base64 |
| 6 | **HTML Compiler** | The Frontend Developer | Final markdown + image → single self-contained, mobile-responsive, portable HTML file + `run.json` execution log |

```
raw query
   │
   ▼
[1] Intake  ──►  Brief (JSON)
   │
   ▼
[2] Research ──► grounded markdown facts + links
   │
   ▼
[3] Writer  ──► draft itinerary (markdown)
   │
   ▼
[4] Editor  ──► approved? ──No──► back to [3] (max 3 rounds)
   │ Yes
   ▼
[5] Image   ──► Base64 hero image
   │
   ▼
[6] HTML Compiler ──► itinerary.html + run.json
```

---

## 📂 Project Structure

```
Content Factory/
├── content_factory/            # Core pipeline package
│   ├── __init__.py             # Public API surface
│   ├── intake.py               # Role 1 — brief builder / clarifying questions
│   ├── research.py             # Role 2 — search provider interface + research artifact
│   ├── writer.py                # Role 3 — narrative itinerary generation
│   ├── editor.py                 # Role 4 — logistics/budget/link quality gate
│   ├── image.py                    # Role 5 — scene prompt + image artifact generation
│   ├── html.py                      # Role 6 — markdown → self-contained HTML compiler
│   ├── pipeline.py                   # Orchestrates all 6 roles + revision loop + run.json logging
│   └── schemas.py                     # Brief / run-log schema definitions & validation
│
├── tests/                        # Unit tests, one module per pipeline role
│   ├── test_intake.py
│   ├── test_research.py
│   ├── test_writer.py
│   ├── test_editor.py
│   ├── test_image.py
│   └── test_pipeline.py
│
├── run.py                        # CLI: Sprint 1 — intake/brief builder only
├── run_research.py               # CLI: run Role 2 in isolation
├── run_writer.py                 # CLI: run Role 3 in isolation
├── run_image.py                  # CLI: run Role 5 in isolation
├── run_pipeline.py               # CLI: run the full end-to-end pipeline
├── run_gradio.py                 # Gradio web UI for the full pipeline
│
├── brief.json / research.json / itinerary.md / image_artifact.json / run.json / itinerary.html
│                                # Sample artifacts produced by each pipeline stage
│
├── PRD.md                        # Full product requirements document
├── AGENTS.md                     # Instructions for AI coding agents working in this repo
├── sprint_breakdown.md            # Sprint-by-sprint delivery plan
├── sprint1_dev_journal.md … sprint8_dev_journal.md   # Dev journals per sprint
├── travel-itinerary-factory-agile-backlog.md          # Full epics/user-stories backlog
└── Screenshort images/            # UI/output screenshots
```

---

## ⚙️ Tech Stack

- **Language:** Python 3.11+
- **Core dependencies:** standard library only (`json`, `re`, `datetime`, `dataclasses`, `pathlib`, `base64`, `zlib`, `struct`) — the pipeline logic itself has **zero third-party runtime dependencies**
- **Demo UI:** [Gradio](https://www.gradio.app/) (only required for `run_gradio.py`)
- **Testing:** `pytest`, with one test module per pipeline role

> **Note:** The current implementation is fully self-contained and deterministic — research, writing, and image generation are implemented with local rule-based/mock providers (`MockSearchProvider`, a procedurally generated placeholder image, etc.) rather than live external API calls. The `research.SearchProvider` protocol and `pipeline.run_full_pipeline()`'s injectable `search_provider` / `itinerary_creator` / `image_creator` parameters are the seams designed for swapping in real LLM/search/image API calls (e.g. OpenAI's `gpt-5`, a search-enabled model, and an image model) without touching the orchestration logic.

---

## 🚀 Getting Started

### 1. Clone and set up

```bash
git clone <your-repo-url>
cd "Content Factory"
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install gradio          # only needed for the web UI
```

### 2. Run the full pipeline (CLI)

```bash
python run_pipeline.py "5 days in Kyoto, mid-tier budget, couple, relaxed pace" \
  --output run.json \
  --html-output itinerary.html \
  --max-revisions 3
```

This prints the full run log as JSON and writes:
- `run.json` — complete execution log (every stage's input/output, editor verdicts, revision rounds)
- `itinerary.html` — the final, self-contained, offline-viewable itinerary

### 3. Run a single stage in isolation

```bash
python run.py "Weekend trip to Lisbon" --interactive     # Role 1 — Intake
python run_research.py                                   # Role 2 — Research
python run_writer.py                                      # Role 3 — Writer
python run_image.py                                       # Role 5 — Image
```

### 4. Launch the interactive Gradio demo

```bash
python run_gradio.py
```

Opens a local web UI where you can enter a travel prompt, adjust the max editor-revision rounds, and view/download the generated itinerary, research notes, HTML preview, and run log.

### 5. Run the test suite

```bash
pytest tests/
```

---

## 📄 Sample Artifacts

The repo ships with example output from a full pipeline run so you can inspect the data contracts without executing anything:

- [`brief.json`](./brief.json) — structured output of Role 1
- [`research.json`](./research.json) — structured output of Role 2
- [`itinerary.md`](./itinerary.md) — approved markdown itinerary from Role 3/4
- [`image_artifact.json`](./image_artifact.json) — Role 5 output
- [`itinerary.html`](./itinerary.html) — final self-contained deliverable from Role 6
- [`run.json`](./run.json) — full pipeline execution log

---

## ✅ Definition of Done (per the PRD)

- **Zero hallucination leaks** — every landmark, restaurant, and event referenced is grounded in the research artifact.
- **Clean programmatic loop control** — the Writer ↔ Editor critique loop exits immediately on an `approved: true` verdict, or terminates gracefully at the revision cap.
- **Full portability** — the compiled HTML file works completely offline, with the hero image embedded as a Base64 data URI (no external asset dependencies).

---

## 📚 Further Reading

- [`PRD.md`](./PRD.md) — full product requirements document
- [`sprint_breakdown.md`](./sprint_breakdown.md) — sprint-by-sprint delivery plan
- [`travel-itinerary-factory-agile-backlog.md`](./travel-itinerary-factory-agile-backlog.md) — epics and user stories
- [`AGENTS.md`](./AGENTS.md) — instructions for AI coding agents contributing to this repo
- `sprint1_dev_journal.md` … `sprint8_dev_journal.md` — build-in-public dev journals documenting the project sprint by sprint

---

## 🗺️ Roadmap / Ideas for Extension

- Swap `MockSearchProvider` for a real search-enabled LLM (e.g. a `gpt-5-search-api`-style model) via the `SearchProvider` protocol
- Swap the placeholder image generator for a real text-to-image API call in `image.py`
- Add multi-day trip caching so re-running a query doesn't re-run stages whose upstream inputs haven't changed
- Expand the Editor's logistics check with real geocoding/distance data instead of heuristic proximity checks
