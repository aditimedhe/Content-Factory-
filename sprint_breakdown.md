# Sprint Breakdown: Personalized Travel Itinerary & Local Guide Factory

*Assumption: 2-week sprints, single small dev team, sequential dependency-driven order*

---

## Sprint 0: Project Setup & Foundations (Prep Sprint)

**Goal:** Environment, SDKs, and skeleton pipeline scaffolding ready.

**Tasks:**
- Set up Python 3.11+ project structure
- Configure OpenAI API SDK (or equivalent) credentials/config
- Set up markdown, base64, json, re, datetime, os libraries
- Define shared data contracts: `brief` schema, run.json schema
- Stub out 6-role pipeline function signatures (no logic yet)

**Deliverable:** Empty but runnable pipeline skeleton + config files

---

## Sprint 1: User Intake & Preference Capture

**Epic:** EPIC 1
**Features:** 1.1 Conversational Clarification Engine

**Stories:**
- 1.1.1 Generate ≤3 context-aware clarifying questions
- 1.1.2 Compile answers into structured `brief` JSON payload
- 1.1.3 Skip clarification if brief is already inferable

**Sprint Goal:** Role 1 (Luxury Concierge) fully functional and testable in isolation.

**Definition of Done:**
- Given any raw query, valid `brief` JSON is produced
- Unit tests cover: full-question path, skip path, malformed input path

---

## Sprint 2: Real-World Research & Anti-Hallucination Grounding

**Epic:** EPIC 2
**Features:** 2.1 Live Web Research Retrieval

**Stories:**
- 2.1.1 Live web search scoped to destination + date range
- 2.1.2 Markdown bullets with real inline hyperlinks
- 2.1.3 Fallback/error path for empty search results

**Sprint Goal:** Role 2 (Local Scout) returns grounded, sourced markdown facts.

**Definition of Done:**
- `brief` -> research call -> markdown output with verifiable links
- Retry/error logging implemented for empty results

---

## Sprint 3: Narrative Itinerary Generation

**Epic:** EPIC 3
**Features:** 3.1 Day-by-Day Narrative Drafting

**Stories:**
- 3.1.1 Day-by-day narrative markdown itinerary
- 3.1.2 ≥3 naturally embedded descriptive hyperlinks
- 3.1.3 Accept optional critique feedback for revisions

**Sprint Goal:** Role 3 (Writer) produces a full draft itinerary from brief + research.

**Definition of Done:**
- End-to-end: brief + research -> narrative markdown draft
- Feedback-aware revision path tested with mock critique input

---

## Sprint 4: Automated Logistics & Quality Gate

**Epic:** EPIC 4
**Features:** 4.1 Structured Itinerary Auditing, 4.2 Iterative Correction Loop

**Stories:**
- 4.1.1 Geographic feasibility check (morning/afternoon proximity)
- 4.1.2 Budget/pace constraint matching against brief
- 4.1.3 Strict JSON schema output `{"approved": bool, "feedback": string}`
- 4.2.1 Auto-route failed critiques back to Writer
- 4.2.2 Cap correction loop at 3 rounds, log graceful failure

**Sprint Goal:** Role 4 (Editor) + full critique loop wired to Role 3.

**Definition of Done:**
- Full Writer <-> Editor loop runs end-to-end, capped at 3 iterations
- run.json captures every round's verdict and feedback

---

## Sprint 5: Visual Asset Generation

**Epic:** EPIC 5
**Features:** 5.1 Scene Description & Image Synthesis

**Stories:**
- 5.1.1 1-2 sentence visual scene prompt from approved itinerary
- 5.1.2 Generate + store 1536x1024 image as Base64 locally

**Sprint Goal:** Role 5 (Photographer) produces a Base64-encoded hero image.

**Definition of Done:**
- Approved itinerary -> scene prompt -> image -> Base64 string saved
- No external image keywords/instructions leak into prompt

---

## Sprint 6: Portable Deliverable Compilation

**Epic:** EPIC 6
**Features:** 6.1 Markdown-to-HTML Conversion, 6.2 Self-Contained Asset Bundling

**Stories:**
- 6.1.1 Clean markdown-to-HTML conversion
- 6.1.2 Mobile-responsive CSS
- 6.2.1 Embed hero image as data-URI (fully offline)
- 6.2.2 Comprehensive run.json execution log

**Sprint Goal:** Role 6 (HTML Compiler) outputs final self-contained HTML + run.json.

**Definition of Done:**
- Single HTML file opens fully offline with no broken assets
- run.json includes brief, research, drafts, critique rounds, final status

---

## Sprint 7: End-to-End Integration, Reliability & Hardening

**Epics:** EPIC 7 (cross-cutting), full pipeline integration
**Features:** 7.1 Zero Hallucination Enforcement, 7.2 Deterministic Orchestration

**Stories:**
- 7.1.1 Every recommendation traceable to a research-stage source
- 7.2.1 Strict deterministic 6-role sequencing, fully logged

**Sprint Goal:** Full pipeline (Role 1 -> Role 6) runs reproducibly end-to-end.

**Definition of Done:**
- Zero-hallucination audit passes on sample destinations
- Same input + same live web state -> consistent structural output
- Full run.json trace validated for a complete pipeline execution

---

## Sprint 8: QA, Edge Cases & Release Polish

**Tasks:**
- Test edge cases: no search results, 3x failed critique loop, image gen failure
- Cross-browser/offline testing of final HTML output
- Performance pass (latency across 6 sequential LLM calls)
- Documentation: README, architecture diagram, run.json schema doc
- Final resume/portfolio packaging (sample outputs, demo destinations)

**Sprint Goal:** Production-ready, demo-ready pipeline.

**Definition of Done:**
- All Definition-of-Done success metrics from PRD Section 6 verified
- Demo run produces a polished, portable HTML itinerary with zero broken links/images

---

## Summary Timeline (2-week sprints, ~18 weeks total)

| Sprint | Focus | Weeks |
|---|---|---|
| Sprint 0 | Setup | Week 1-2 |
| Sprint 1 | Intake (Epic 1) | Week 3-4 |
| Sprint 2 | Research (Epic 2) | Week 5-6 |
| Sprint 3 | Writer (Epic 3) | Week 7-8 |
| Sprint 4 | Editor + Loop (Epic 4) | Week 9-10 |
| Sprint 5 | Image Gen (Epic 5) | Week 11-12 |
| Sprint 6 | HTML Compiler (Epic 6) | Week 13-14 |
| Sprint 7 | Integration & Reliability (Epic 7) | Week 15-16 |
| Sprint 8 | QA & Release Polish | Week 17-18 |
