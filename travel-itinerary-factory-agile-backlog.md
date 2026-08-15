# Agile Backlog — Personalized Teavel Itenery & Local Guide


Mapping: each of the PRD's 6 pipeline roles becomes its own Epic (since each is a bounded, independently testable stage), plus one cross-cutting Epic for orchestration, since the loop-control/logging logic doesn't belong to any single role.

---

## EPIC 1: Conversational Intake & Requirements Clarification
*Corresponds to Role 1 — The Luxury Concierge*
**Goal:** Convert a vague travel query into a complete, structured `brief` before any downstream generation happens.

### Feature 1.1 — Dynamic Clarifying Question Engine
- **US-1.1.1:** As a user, I want the system to ask me up to 3 targeted follow-up questions after my initial query, so that I don't have to guess what information the planner needs.
  - *AC:* Question count ≤ 3; questions are context-aware (vary by destination/season), not a static template.
- **US-1.1.2:** As a user, I want the system to capture my travel dates, budget tier (Backpacker/Mid-tier/Luxury), group type (Solo/Couple/Family), and pace preference, so that later stages can tailor recommendations accurately.
  - *AC:* All 4 fields present and non-null in the output payload.
- **US-1.1.3:** As a developer, I want the clarifier to skip a question if the user already supplied that info in the raw query, so that the intake feels natural rather than robotic.

### Feature 1.2 — Structured Brief Output
- **US-1.2.1:** As a downstream pipeline stage (Researcher), I want the `brief` delivered as a strict, schema-validated JSON object, so that I can consume it programmatically without re-parsing free text.
  - *AC:* Brief validates against a defined JSON schema (destination, dates, budget_tier, group_type, pace, raw_query).
- **US-1.2.2:** As a developer, I want malformed or incomplete briefs to raise a validation error rather than silently propagate, so that bad input doesn't corrupt the whole run.

---

## EPIC 2: Real-Time Research & Anti-Hallucination Grounding
*Corresponds to Role 2 — The Local Scout*
**Goal:** Ground every downstream recommendation in verifiably current, real-world information.

### Feature 2.1 — Live Web Research Integration
- **US-2.1.1:** As a user, I want the itinerary to reflect festivals, events, or seasonal happenings specific to my actual travel dates, so that my trip feels current rather than generic.
- **US-2.1.2:** As a user, I want the system to flag temporary closures (renovations, holidays, etc.) of key landmarks, so that I don't plan around something that's inaccessible.
- **US-2.1.3:** As a user, I want trending, currently-open local food spots surfaced instead of stale "best of" lists, so that recommendations don't include long-closed restaurants.

### Feature 2.2 — Verifiable Source Attribution
- **US-2.2.1:** As a user, I want research findings delivered with real, working inline hyperlinks to booking portals or local guides, so that I can verify and act on recommendations directly.
  - *AC:* Every link returned resolves to a live, fetched URL (not fabricated); links are embedded in markdown bullet format.
- **US-2.2.2:** As a developer, I want the researcher's output stored as a discrete artifact (not merged into prose yet), so that the Writer and Editor stages can independently validate facts against it later.

---

## EPIC 3: Narrative Itinerary Generation
*Corresponds to Role 3 — The Narrative Travel Writer*
**Goal:** Turn the brief + research into a compelling, day-by-day itinerary grounded in real sources.

### Feature 3.1 — Day-by-Day Narrative Drafting
- **US-3.1.1:** As a user, I want a day-by-day itinerary written in engaging narrative style (not a bare bullet list), so that reading my trip plan feels enjoyable, not clinical.
- **US-3.1.2:** As a user, I want the itinerary to reflect my stated budget, pace, and group type throughout every day, not just the first, so that the whole trip stays consistent with my preferences.

### Feature 3.2 — Source-Linked Content Integration
- **US-3.2.1:** As a user, I want at least 3 natural inline hyperlinks (with descriptive anchor text, not "click here") drawn from the Scout's research, so that I can quickly jump to booking or info pages.
- **US-3.2.2:** As a developer, I want the Writer to accept prior critique feedback as optional input, so that revision rounds improve the draft instead of regenerating from scratch.

### Feature 3.3 — Structured Markdown Output
- **US-3.3.1:** As the Editor stage, I want the itinerary delivered as clean, consistently structured markdown (headers per day, consistent list formatting), so that automated parsing and later HTML conversion don't break.

---

## EPIC 4: Automated Quality Assurance & Logistics Audit
*Corresponds to Role 4 — The Travel Logistician & Route Auditor*
**Goal:** Enforce a deterministic quality gate before anything reaches the user, with a bounded correction loop.

### Feature 4.1 — Logistics & Geography Validation
- **US-4.1.1:** As a user, I want the system to catch itineraries that require excessive backtracking or unrealistic transit between morning/afternoon activities, so that my actual trip isn't exhausting.
- **US-4.1.2:** As a product owner, I want this check reproducible and rule-based (not vibes-based), so that QA behavior is consistent across runs.

### Feature 4.2 — Constraint Compliance Check
- **US-4.2.1:** As a user, I want the audit to verify the plan actually matches my stated budget tier and pace, so that a "backpacker" brief doesn't end up with luxury-only suggestions.

### Feature 4.3 — Hyperlink Integration Validation
- **US-4.3.1:** As a developer, I want the auditor to confirm hyperlinks are naturally woven into the narrative (not dumped as a raw list), so that the final deliverable reads professionally.

### Feature 4.4 — Structured Pass/Fail Verdict & Correction Loop
- **US-4.4.1:** As a developer, I want the Editor to output a strict JSON verdict `{"approved": bool, "feedback": string}`, so that the orchestrator can branch programmatically without parsing free text.
- **US-4.4.2:** As a developer, I want a failed verdict to route feedback back to the Writer for revision, capped at 3 rounds, so that the pipeline can't loop indefinitely.
- **US-4.4.3:** As a product owner, I want the pipeline to gracefully proceed (with a logged warning) if the cap is reached without approval, rather than crash, so that a run always terminates with *some* deliverable.

---

## EPIC 5: Visual Asset Generation
*Corresponds to Role 5 — The Travel Photographer*
**Goal:** Produce a fitting, high-quality hero image for the approved itinerary.

### Feature 5.1 — Scene Description Generation
- **US-5.1.1:** As a developer, I want a 1–2 sentence visual scene description automatically derived from the approved itinerary, so that the image prompt doesn't need manual authoring per run.
- **US-5.1.2:** As a developer, I want the scene prompt to avoid instruction-style keywords ("create", "generate") that can trip image-model filters, so that generation succeeds reliably.

### Feature 5.2 — Image Generation & Local Encoding
- **US-5.2.1:** As a user, I want a landscape (1536×1024) feature image representative of my trip, so that the final itinerary has visual appeal.
- **US-5.2.2:** As a developer, I want the generated image converted and stored as a Base64 string locally, so that the final HTML has no external image dependency.

---

## EPIC 6: Portable HTML Compilation & Delivery
*Corresponds to Role 6 — The Frontend Developer*
**Goal:** Package the finished itinerary into a single, offline-capable, professional HTML file.

### Feature 6.1 — Markdown-to-HTML Conversion
- **US-6.1.1:** As a user, I want the final markdown itinerary cleanly converted to HTML with no stray formatting artifacts (e.g. leftover asterisks, broken lists), so that the deliverable looks polished.
- **US-6.1.2:** As a user, I want a modern, mobile-responsive stylesheet applied, so that I can view my itinerary comfortably on my phone while traveling.

### Feature 6.2 — Self-Contained Asset Embedding
- **US-6.2.1:** As a user, I want the hero image embedded directly as a data-URI, so that the HTML file works completely offline with zero broken image links.
- **US-6.2.2:** As a developer, I want the output to be a single `.html` file (no separate asset folder), so that delivery/sharing is trivial (one file, one email attachment).

### Feature 6.3 — Execution Logging
- **US-6.3.1:** As a developer, I want a comprehensive `run.json` log capturing each stage's input/output and any critique-loop iterations, so that I can debug or audit any run after the fact.

---

## EPIC 7: Pipeline Orchestration & Reliability *(Cross-Cutting)*
*Not tied to a single role — governs how Epics 1–6 connect.*
**Goal:** Ensure the 6-stage chain runs deterministically, handles failures gracefully, and stays observable end-to-end.

### Feature 7.1 — Sequential State Handoff
- **US-7.1.1:** As a developer, I want each stage's output validated against an expected schema before being passed to the next stage, so that a malformed output from Stage N doesn't silently corrupt Stage N+1.

### Feature 7.2 — Critique Loop Controller
- **US-7.2.1:** As a developer, I want a single orchestrator function that manages the Writer↔Editor loop (call, check verdict, re-call with feedback, or exit), so that loop logic isn't duplicated across the codebase.
- **US-7.2.2:** As a product owner, I want loop iteration count and outcome logged at each round, so that we can measure how often revisions are actually needed (quality signal for prompt tuning).

### Feature 7.3 — Error Handling & Graceful Degradation
- **US-7.3.1:** As a developer, I want any stage failure (API timeout, malformed JSON, image-gen rejection) to be caught and logged without crashing the whole run, so that partial failures don't waste the entire pipeline's prior work.

### Feature 7.4 — End-to-End Observability
- **US-7.4.1:** As a product owner, I want a single `run.json` that stitches together every stage's raw input/output, timestamps, and loop history, so that "Zero Hallucination Leaks" and "Programmatic Cleanliness" (per the PRD's Definition of Done) can be audited after the fact rather than trusted blindly.

---

## Suggested Sprint Grouping (if useful)

| Sprint | Focus |
|---|---|
| Sprint 1 | Epic 1 (Intake) + Epic 7.1 (state handoff scaffolding) |
| Sprint 2 | Epic 2 (Research/grounding) — highest hallucination risk, de-risk early |
| Sprint 3 | Epic 3 (Writer) + Epic 4 (Editor/critique loop) — these are tightly coupled, build together |
| Sprint 4 | Epic 5 (Image) + Epic 6 (HTML compiler) |
| Sprint 5 | Epic 7.2–7.4 (orchestration hardening, logging, error handling) + end-to-end test pass |

This groups Writer+Editor together deliberately — the critique loop is the riskiest piece of control-flow in the whole system and benefits from being built and tested as one unit rather than integrated late.
