# Product Requirement Document (PRD)

## Project Title
**Personalized Travel Itinerary & Local Guide Factory**

---

## 1. Overview & Objective

The Personalized Travel Itinerary & Local Guide Factory is an automated, multi-step GenAI content pipeline. It transforms raw user travel preferences into a deeply customized, fact-checked, and logistically verified digital travel itinerary.

Standard LLM travel planners suffer from two major flaws: hallucinated recommendations and outdated local information (e.g., suggesting a restaurant that closed last year or a museum closed for renovations). This project solves these issues by implementing a deterministic prompt workflow featuring real-world web research, automated logistical critique loops, and self-contained portable HTML artifact delivery.

---

## 2. Target Audience & Resume Value

- **Target Audience:** Boutique travel agencies, independent concierges, or tech-savvy travelers.
- **Resume Engineering Value:** Demonstrates proficiency in deterministic prompt chaining, multi-step pipeline architectures, anti-hallucination grounding (via search tools), programmatic structured evaluation (JSON loop verification), and asset bundling.

---

## 3. System Architecture & Workflow

The system relies on a sequential chain of 6 specialized AI roles where the output of each step serves as the contextual input for the next.

---

## 4. Detailed Component Specifications

### Role 1: The Luxury Concierge (Clarifier)
- **Input:** Raw destination topic query.
- **Process:** Dynamically generates up to 3 context-aware clarifying questions to capture crucial variables: travel dates, budget category (Backpacker, Mid-tier, Luxury), group type (Solo, Couple, Family), and preferred pace.
- **Output:** A structured `brief` payload containing all user responses.

### Role 2: The Local Scout (Researcher)
- **Input:** The structured `brief`.
- **Process:** Calls a web-search-enabled LLM to crawl the live internet for the requested dates. It searches for specific local festivals, temporary closures of key monuments, and trending culinary spots.
- **Output:** Markdown-formatted bulleted facts embedded with active, real-world inline hyperlinks to booking portals or local guides.

### Role 3: The Narrative Travel Writer (Writer)
- **Input:** The structured `brief` + research data from the Local Scout. (Optional: feedback from previous failed critique rounds).
- **Process:** Crafts a compelling, day-by-day narrative travel itinerary. It must naturally weave at least 3 high-quality inline markdown hyperlinks using descriptive anchor text derived from the researcher's findings.
- **Output:** A structured markdown itinerary document.

### Role 4: The Travel Logistician & Route Auditor (Editor)
- **Input:** The drafted markdown itinerary + the initial user `brief`.
- **Process:** Acts as a strict quality gate. Evaluates the itinerary against strict criteria using a JSON schema response format:
  1. *Logistics check:* Are morning and afternoon locations geographically close, or does it require excessive transit?
  2. *Constraint matching:* Does the plan align with the requested budget and pace?
  3. *Hyperlink validation:* Are inline hyperlinks naturally integrated?
- **Output:** A strict JSON object: `{"approved": true/false, "feedback": "string explaining reasoning if false"}`. If false, the workflow initiates an iterative correction loop (capped at 3 rounds) back to the Writer.

### Role 5: The Travel Photographer (Image Designer)
- **Input:** The approved travel itinerary.
- **Process:** Formulates a highly visual, 1-2 sentence scene description optimized for an image generation model (avoiding instruction keywords like "create" or "generate").
- **Output:** Calls an image generation model to create a 1536x1024 landscape feature image, converting and saving it locally as a Base64 string.

### Role 6: The Frontend Developer (HTML Compiler)
- **Input:** The finalized markdown itinerary + the image Base64 string.
- **Process:** Strips out accidental formatting discrepancies, converts markdown to raw HTML elements, and injects a modern, mobile-responsive CSS stylesheet. The image is embedded directly into the source as a data-URI.
- **Output:** A single, self-contained, completely portable HTML file alongside a comprehensive execution log saved as `run.json`.

---

## 5. Technical Stack & Dependencies

- **Core Language:** Python 3.11+
- **LLM Orchestration:** OpenAI API SDK (or comparable ecosystem setup)
- **Text Model:** High-capability reasoning model (`gpt-5` or equivalent) for writing/editing
- **Search Model:** Search-enabled API (`gpt-5-search-api` or equivalent)
- **Image Model:** Latent diffusion text-to-image API (`gpt-image-1-mini` or equivalent)
- **Parsing & Rendering:** `markdown` library, Python standard libraries (`os`, `json`, `base64`, `re`, `datetime`)

---

## 6. Definition of Done (Success Metrics)

- **Zero Hallucination Leaks:** Every single landmark, restaurant, and event generated actually exists and functions according to the current web context.
- **Programmatic Cleanliness:** The critique loop executes flawlessly, exiting immediately upon receiving a `true` validation verdict or gracefully terminating at the iteration cap.
- **Portability:** The compiled HTML file operates completely offline without external image asset dependencies.
