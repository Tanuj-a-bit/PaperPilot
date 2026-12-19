# PaperPilot — Comprehensive Project Documentation & Report Reference

> **Project Title:** PaperPilot — An AI-Powered Academic Research Assistant & PhD Literature Roadmap Engine  
> **Repository:** `https://github.com/Tanuj-a-bit/PaperPilot`  
> **Academic Context (from `PaperPilot_Phase1 2.pptx`):** Artificial Intelligence Product Management (`MCA263D1`), Computer Science and Engineering (AI & ML), RV College of Engineering  

---

## 1. Executive Summary & Problem Statement

### 1.1 The Problem
Academic literature reviews require reading large volumes of lengthy research papers, extracting objectives and methodologies, comparing experimental settings, and identifying open limitations. At scale, this process is time-consuming and difficult to organize—especially for PhD scholars and project teams entering a new domain. Meanwhile, general-purpose AI assistants frequently produce unsupported or hallucinated claims that are difficult to trace back to primary sources.

### 1.2 The Solution
**PaperPilot** is a zero-local-storage, live-streaming academic research assistant powered by **Google Gemini** and open scholarly APIs (**OpenAlex**, **arXiv**, and **Semantic Scholar**). Instead of downloading PDFs to disk or maintaining persistent vector databases, PaperPilot fetches metadata and abstracts on the fly and streams them into Gemini's context window to deliver:
1. **Guided PhD Literature Roadmaps** (4-stage progressive learning path with progress tracking).
2. **Multi-Source Live Academic Search** across IEEE, ACM, Springer, Elsevier, Nature, and arXiv preprints.
3. **Citation-Grounded Q&A** tied directly to retrieved papers, authors, and venues.
4. **Multi-Paper Structured Comparison** across objectives, methods, benchmarks, findings, and limitations.
5. **PhD Research Gap & Thesis Direction Discovery** synthesized from recurring cross-paper limitations.

### 1.3 Target Users
- Undergraduate and final-year engineering project teams
- Postgraduate students conducting literature surveys
- PhD scholars and research fellows
- Faculty members and academic mentors

---

## 2. System Architecture & Data Flow

PaperPilot uses a **stateless, zero-disk-storage** client-server architecture:

```text
User Browser (HTML5 / CSS3 / Vanilla JS + Marked.js)
        │
        ▼  (REST JSON over HTTP)
FastAPI Server (server.py)
        │
        ├──► /api/search  ──► Unified Search (src/apis/unified_search.py)
        │                        ├── OpenAlex API (openalex_client.py)
        │                        ├── arXiv Atom API (arxiv_client.py)
        │                        └── Semantic Scholar API (semantic_scholar_client.py)
        │
        ├──► /api/roadmap ──► PhD Roadmap Engine (src/features/roadmap.py)
        ├──► /api/qa      ──► Live Academic Q&A (src/features/core_features.py)
        ├──► /api/compare ──► Multi-Paper Comparison (src/features/core_features.py)
        └──► /api/gaps    ──► Research Gap Discovery (src/features/core_features.py)
                                 │
                                 ▼
                      Gemini LLM Wrapper (src/llm/gemini_client.py)
                      (gemini-3.5-flash-lite + fallback chain + retry backoff)
```

### Key Architectural Decisions
- **Zero Local Storage:** No uploaded or fetched PDFs are written to the filesystem. All paper metadata and abstracts live transiently in browser memory (`activePapers` in `static/app.js`) and API request/response payloads.
- **Multi-Source Aggregation & Deduplication:** `search_academic_papers()` in `src/apis/unified_search.py` queries OpenAlex, arXiv, and Semantic Scholar, normalizing fields (`id`, `title`, `authors`, `year`, `summary`, `venue`, `source`, `pdf_url`, `arxiv_id`) and deduplicating by alphanumeric-normalized title.
- **Resilient LLM Wrapper:** `generate()` in `src/llm/gemini_client.py` implements an ordered fallback model chain (`[GEMINI_MODEL, "gemini-3.5-flash-lite", "gemini-flash-latest", "gemini-3.5-flash"]`) with exponential backoff (`4s`, `8s`, `16s`) for `ResourceExhausted` (HTTP 429) and `InternalServerError`, and immediate model switching on `NotFound` (HTTP 404).

---

## 3. Technology Stack

| Layer | Technology / Library | Purpose in Project |
|---|---|---|
| **Frontend** | HTML5, CSS3, Vanilla JavaScript | Custom "Library at Dusk" editorial UI (`static/index.html`, `static/style.css`, `static/app.js`) |
| **Markdown Rendering** | `marked.js` (CDN) | Renders Gemini's Markdown tables, Q&A responses, and gap analyses in the browser |
| **Backend API** | Python, `FastAPI`, `Uvicorn`, `Pydantic` | Serves static assets and REST endpoints (`/api/search`, `/api/roadmap`, `/api/qa`, `/api/compare`, `/api/gaps`) |
| **LLM Integration** | `google-generativeai` | Connects to Google Gemini (`gemini-3.5-flash-lite` primary model) |
| **Academic Data APIs** | `requests`, `xml.etree.ElementTree`, `urllib.parse` | Live HTTP/REST & Atom XML querying for OpenAlex, Semantic Scholar, and arXiv |
| **Configuration** | `python-dotenv` | Loads `GEMINI_API_KEY` and optional `SEMANTIC_SCHOLAR_API_KEY` from `.env` |
| **Legacy / Optional Modules** | `streamlit`, `pymupdf` (`fitz`), `chromadb` | Alternative Streamlit prototype (`app.py`) and in-memory PDF chunking/ChromaDB modules |

---

## 4. Complete File & Module Inventory

### 4.1 Root Files
| File | Description |
|---|---|
| `server.py` | **Primary Backend Entrypoint.** FastAPI application (`PaperPilot API`) serving `static/index.html` at `/` and exposing 5 `POST` endpoints (`/api/search`, `/api/roadmap`, `/api/qa`, `/api/compare`, `/api/gaps`). |
| `requirements.txt` | Lists Python dependencies (`streamlit>=1.30.0`, `google-generativeai>=0.8.0`, `pymupdf>=1.24.0`, `chromadb>=0.5.0`, `requests>=2.31.0`, `python-dotenv>=1.0.0`). *(Note: `fastapi` and `uvicorn` are also required to run `server.py`.)* |
| `README.md` | Project overview, feature list, quickstart commands, and tech stack summary. |
| `.env` | Local environment variables (`GEMINI_API_KEY`, excluded from Git via `.gitignore`). |
| `.gitignore` | Excludes `.env`, `__pycache__/`, `*.pyc`, `.venv/`, `venv/`. |
| `PaperPilot_Phase1 2.pptx` | Original Phase 1 project proposal presentation (15 slides covering problem statement, AIPM framework, architecture, data & evaluation plans). |
| `app.py` | Earlier Streamlit UI prototype styled with the "Library at Dusk" CSS overrides. *(Note: `app.py` was superseded by `server.py` + `static/` and still references the older function names `live_arxiv_qa` and `live_compare_arxiv`.)* |

### 4.2 Configuration & LLM Layer (`src/`)
| File | Key Symbols & Behavior |
|---|---|
| `src/config.py` | Loads `.env`; defines `GEMINI_API_KEY`, `GEMINI_MODEL = "gemini-3.5-flash-lite"`, `EMBEDDING_MODEL = "models/text-embedding-004"`, `CHUNK_SIZE = 500`, `CHUNK_OVERLAP = 50`, `TOP_K = 10`, `SEMANTIC_SCHOLAR_API_KEY`, `SEMANTIC_SCHOLAR_BASE`, `ARXIV_API`, `OPENALEX_API`. |
| `src/llm/gemini_client.py` | Configures `google.generativeai`; provides `generate(prompt, system_instruction=None, max_retries=3)` with `FALLBACK_MODELS` and exponential backoff (`delay = 4`, doubled on each retry). |

### 4.3 Academic API Clients (`src/apis/`)
| File | Key Symbols & Behavior |
|---|---|
| `src/apis/openalex_client.py` | `query_openalex_live(query, max_results=8)`: Queries `https://api.openalex.org/works` (up to 25 results/request), reconstructs abstracts from `abstract_inverted_index`, extracts up to 3 authors + `"et al."`, detects publisher tags (`IEEE`, `arXiv`, or venue/host name), and resolves PDF/DOI/landing URLs with `NoneType` guards. |
| `src/apis/arxiv_client.py` | `query_arxiv_live(query, max_results=8)`: Queries `http://export.arxiv.org/api/query` sorted by relevance, parses Atom XML via `xml.etree.ElementTree`, extracts title, abstract, publication year, authors, `arxiv_id`, and constructs `https://arxiv.org/pdf/{arxiv_id}.pdf`. |
| `src/apis/semantic_scholar_client.py` | `query_semantic_scholar_live(query, max_results=7)`: Queries `https://api.semanticscholar.org/graph/v1/paper/search` with optional `x-api-key` header (`SEMANTIC_SCHOLAR_API_KEY`), detects `IEEE` via `10.1109` DOI prefix or venue name, and gracefully returns `[]` on rate limit (`429`) or error so OpenAlex/arXiv remain unaffected. |
| `src/apis/unified_search.py` | `search_academic_papers(query, source="all", max_results=8)`: Routes to `"arxiv"`, `"openalex"`, `"semanticscholar"`, or `"all"`. In `"all"` mode, aggregates OpenAlex → arXiv → Semantic Scholar, deduplicates by normalized alphanumeric title, and caps at `max_results`. |

### 4.4 Core AI Features (`src/features/`)
| File | Key Symbols & Behavior |
|---|---|
| `src/features/roadmap.py` | `generate_phd_roadmap(topic, papers)`: Sends paper metadata (title, year, authors, first 400 chars of summary) to Gemini to produce a 4-stage JSON curriculum (`Stage 1: Foundations & Prerequisites`, `Stage 2: Core Architectures & Baselines`, `Stage 3: Recent SOTA & Optimization`, `Stage 4: Open Frontier & PhD Research Gaps`). Strips markdown fences, parses with `json.loads(..., strict=False)` and regex fallback, and returns a 2-stage fallback structure if JSON parsing fails. |
| `src/features/core_features.py` | 1. `live_academic_qa(question, topic="", source="all")`: Fetches up to 6 live papers via `search_academic_papers()` and instructs Gemini to answer strictly from the retrieved abstracts with `[Paper Title, Source/Venue]` citations.<br>2. `live_compare_papers(selected_papers)`: Generates a structured Markdown comparison matrix across 5 dimensions (Core Objective, Proposed Method & Architecture, Benchmark/Evaluation Focus, Key Findings & Contributions, Stated or Inherent Limitations), marking missing fields `"Not mentioned in abstract"`.<br>3. `live_research_gaps(topic, live_papers)`: Synthesizes cross-paper limitations into 3 PhD research gaps with Gap Title, Current Failure Mode, Proposed Novel PhD Direction, and Viable Methodology & Expected Contribution. |

### 4.5 Frontend (`static/`)
| File | Key Features & Design |
|---|---|
| `static/index.html` | Single-page application layout featuring a sticky topbar (masthead, global search pill with database selector `all`/`semanticscholar`/`openalex`/`arxiv`, Notes toggle, 9-dots Bento launcher button), 5-tab workspace (`PhD Roadmap`, `Papers Feed`, `Evidence Q&A`, `Compare Matrix`, `Research Gaps`), collapsible right-side Research Scratchpad (`notesDrawer`), spinner overlay, and toast notifications. |
| `static/style.css` | Implements the **"Library at Dusk"** editorial design system: warm cream page background (`#FDFBF7`), white cards (`#FFFFFF`) with 1px `#E7E5E4` borders, dark stone (`#1C1917`), burnt amber primary CTAs (`#B45309`), serif headings (`Charter`/`Georgia`/`Times New Roman`), sans-serif body (`Inter`), stage-colored left borders (`#78716C`, `#1D4ED8`, `#B45309`, `#B91C1C`), and publisher badges (`IEEE` `#006699`, `arXiv` `#B31B1B`). |
| `static/app.js` | Manages client-side state (`activePapers`, `roadmapData`, `readPaperTitles`), API calls via `fetch()`, tab switching, 9-dots Bento menu, per-card 3-dots (`⋮`) context menu (`Ask about this paper`, `Add to Comparison`, `Copy BibTeX Citation`, `Clip to Scratchpad`), reading progress bar calculation, and keyboard shortcuts (`Cmd/Ctrl + J` for scratchpad, `Esc` to close menus). |

### 4.6 Legacy / Unused In-Memory RAG Modules (`src/ingestion/`, `src/retrieval/`)
| File | Description |
|---|---|
| `src/ingestion/in_memory_processor.py` | Contains `extract_text_from_pdf_bytes()` (PyMuPDF `fitz`) and `chunk_extracted_pages()` (`CHUNK_SIZE=500`, `CHUNK_OVERLAP=50`) from an earlier in-memory PDF chunking design. |
| `src/retrieval/in_memory_store.py` | Contains `InMemoryVectorStore` wrapping `chromadb.EphemeralClient()`. Not used by `server.py` after the pivot to zero-storage live API streaming (and references `embed_texts`/`embed_query` which are no longer defined in `src/llm/gemini_client.py`). |

---

## 5. REST API Reference (`server.py`)

| Method & Endpoint | Request Body (`Pydantic`) | Response JSON | Backend Handler |
|---|---|---|---|
| `GET /` | — | HTML (`static/index.html`) | `read_root()` |
| `POST /api/search` | `{ "topic": str, "source": str = "all", "max_results": int = 7 }` | `{ "papers": list[dict] }` | `search_academic_papers()` |
| `POST /api/roadmap` | `{ "topic": str, "papers": list[dict] }` | `{ "roadmap": dict }` | `generate_phd_roadmap()` |
| `POST /api/qa` | `{ "question": str, "topic": str = "" }` | `{ "answer": str, "papers": list[dict] }` | `live_academic_qa()` |
| `POST /api/compare` | `{ "papers": list[dict] }` | `{ "comparison": str }` | `live_compare_papers()` |
| `POST /api/gaps` | `{ "topic": str, "papers": list[dict] }` | `{ "gaps": str }` | `live_research_gaps()` |

---

## 6. UI/UX Highlights ("Library at Dusk")

1. **Editorial Aesthetic over Generic AI Templates:** Warm cream background (`#FDFBF7`), serif typography for academic headings, high-contrast ink-on-paper readability, 1px borders instead of heavy drop shadows, and burnt amber (`#B45309`) primary accents.
2. **9-Dots App Switcher:** Top-right Bento grid menu providing one-click navigation to PhD Roadmap, Papers Feed, Evidence Q&A, Compare Matrix, Thesis Gaps, and Scratchpad.
3. **3-Dots Paper Context Menu (`⋮`):** Every paper card offers contextual actions—single-paper Q&A pre-fill, quick add to comparison, one-click BibTeX citation copy, and clipping directly into the scratchpad.
4. **Collapsible Research Scratchpad (`Cmd/Ctrl + J`):** Persistent side panel during the session for capturing hypotheses, notes, and clipped citations with copy/clear controls.

---

## 7. Setup & Execution Guide

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   pip install fastapi uvicorn
   ```
2. **Configure environment variables (`.env`):**
   ```env
   GEMINI_API_KEY=your_gemini_api_key
   # Optional for higher Semantic Scholar rate limits:
   SEMANTIC_SCHOLAR_API_KEY=your_s2_api_key
   ```
3. **Run the FastAPI server:**
   ```bash
   python3 -m uvicorn server:app --reload --port 8000
   ```
4. **Access the application:** Open `http://localhost:8000` in a web browser.

---

## 8. Limitations & Future Scope (For Report Discussion)

- **Abstract-Level Reasoning vs. Full-Text PDF Parsing:** Currently, live queries reason over paper abstracts and metadata for speed and zero-storage compliance. Full-text PDF streaming (partially prototyped in `src/ingestion/in_memory_processor.py`) can be re-integrated for deeper equation/table extraction.
- **Rate Limits on Free Tiers:** Both the Gemini API free tier and unauthenticated Semantic Scholar API enforce strict requests-per-minute limits; PaperPilot mitigates this with Gemini model fallback + exponential backoff and OpenAlex/arXiv aggregation.
- **Automated Evaluation Suite:** As outlined in `PaperPilot_Phase1 2.pptx` (Slides 13–14), future work includes building a 50–100 question benchmark dataset to quantitatively measure Recall@K, citation support rate, human-verified correctness, and median/P95 latency.
- **Codebase Cleanup:** Removing or updating legacy `app.py` and `src/retrieval/in_memory_store.py` and adding `fastapi` and `uvicorn` to `requirements.txt` will align the repository packaging with the active FastAPI architecture.
