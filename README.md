# Competitive Exam Prep PWA (OPSC ASO Pre-Configured)

A complete, mobile-and-tablet-first Progressive Web App for competitive exam preparation — pre-seeded with the full **OPSC Assistant Section Officer (ASO)** profile and architected to switch seamlessly to any other exam via database configuration.

## Highlights

- **Multi-Exam Relational Architecture:** All 9 core tables (`exams`, `syllabus_nodes`, `cards`, `review_logs`, `pyqs`, `mock_attempts`, `study_plans`, `study_plan_days`, `source_profiles`) are scoped by `exam_id`.
- **FSRS Spaced Repetition (`py-fsrs`):**
  - Exam-date interval cap derived from your active study plan so cards are never scheduled past exam day.
  - Smart daily queue balancing **60% Static / 40% Current Affairs**, configurable daily new-card cap, Current Affairs month windows (`3m / 6m / 12m`), PYQ-only filter, and automatic **Leech Deck** flagging (`lapses >= 4`).
  - Supports **Basic**, **Cloze** (`{{c1::answer::hint}}`), and **MCQ Exam-Confidence Mode** (`Sure / 50-50 / Guess / Skip`) with live `−0.25` expected-value tracking.
- **Dynamic Prep Planner & One-Click Rebalance:**
  - Splits your timeline into **Foundation**, **Practice**, and **Revision (~22%)** phases while reserving **~25%** daily time for FSRS reviews + Current Affairs.
  - Enforces minimum balanced coverage across all three written papers (protecting OPSC ASO sectional cutoffs) plus Paper IV practical sessions.
  - **One-Click Rebalance** redistributes uncompleted topics across remaining days without modifying past completed logs.
- **PYQ Studio & Timed Mock Simulator:**
  - Topic-wise PYQ practice with one-tap **"Send to Flashcards"** conversion.
  - Timed exam simulator enforcing exact paper durations (`90m` Paper I/II, `120m` Paper III), question palette, `−0.25` negative marking, category-wise sectional qualifying pass/fail (`UR/SEBC 35%`, `SC/ST 30%`, `PwD 28%`), and topic accuracy breakdown.
- **Prep Guide & Readiness Dashboard:**
  - Interactive negative-marking break-even & expected-value calculator, English + Odia (`Noto Sans Oriya`) syllabus checklist with mastery bars, full booklist, and interactive Paper IV Computer Skill Test checklist.
- **Offline-First Installable PWA:**
  - IndexedDB cache for today's study plan and due flashcard queue + automatic background outbox sync (`client_review_id` idempotent batching) when reconnecting.
- **Zero-Extra-Cost Local Ingestion CLI:**
  - Fetch RSS feeds, webpages, and Google News queries locally and generate flashcards via `claude -p`, any custom CLI agent (`--provider cmd`), or offline Markdown briefs (`--provider brief`).

---

## Repository Structure

```
api/index.py             # Vercel serverless FastAPI entrypoint
backend/                 # FastAPI + SQLAlchemy 2.0 + Pydantic v2 + FSRS engine
  routers/               # auth, exams, cards, pyqs, mocks, plans, stats, admin
  services/              # srs, planner, scoring, ingestion, pyq_import, stats
  tests/                 # pytest suite covering auth, seed, srs, planner, scoring, ingestion, pyq import
frontend/                # React 18 + TypeScript + Vite + Tailwind v3 + vite-plugin-pwa + IndexedDB
scripts/                 # Local terminal CLIs: ingest.py, import_pyq.py, make_icons.py
seeds/                   # OPSC ASO full seed (syllabus, 45 starter cards, 20 sample PYQs, prep guide)
DEPLOY.md                # Step-by-step ₹0/month Vercel Hobby + Neon Postgres deployment guide
```

---

## Quick Start (Local SQLite)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements-dev.txt -r scripts/requirements.txt
cp .env.example .env

python -m backend.cli init-db --seed
python scripts/make_icons.py

# Terminal 1: Backend API
uvicorn backend.main:app --reload --port 8000

# Terminal 2: Frontend PWA
cd frontend && npm install && npm run dev
```

Default local PINs (configured in `.env`):
- **Learner PIN:** `123456`
- **Admin PIN:** `999999` (unlocks `/admin`)

Run tests:
```bash
pytest -q
```

---

## Local CLI Workflows

### 1. Batch Flashcard Ingestion (`scripts/ingest.py`)
```bash
# Zero-billing Claude Code CLI provider
python scripts/ingest.py --exam opsc-aso --days 14 --provider claude-cli

# Any local CLI agent reading prompt from stdin and printing JSON to stdout
python scripts/ingest.py --exam opsc-aso --days 14 --provider cmd --ai-cmd "my-agent-cli"

# Zero-billing Markdown brief workflow (paste into any AI chat)
python scripts/ingest.py --exam opsc-aso --days 14 --provider brief
python scripts/ingest.py --exam opsc-aso --import-json staging/output.json

# Test with bundled example (3 valid cards + 1 intentional invalid schema card)
python scripts/ingest.py --exam opsc-aso --import-json scripts/examples/sample_ingest_output.json
```

Add `--auto-publish` to publish directly; otherwise cards land in **`/admin` → Inbox** (`pending_review`).

### 2. PYQ Paper Importer (`scripts/import_pyq.py`)
```bash
# Dry-run validate a CSV or JSON PYQ sheet
python scripts/import_pyq.py --exam opsc-aso --file scripts/examples/sample_pyqs.csv --dry-run

# Import verified CSV/JSON into the database
python scripts/import_pyq.py --exam opsc-aso --file path/to/paper.json

# Extract raw text from a PYQ PDF into a reviewable JSON template (staging/)
python scripts/import_pyq.py --exam opsc-aso --file path/to/paper.pdf --year 2022 --paper paper_1
```

### 3. Database CLI (`python -m backend.cli`)
```bash
python -m backend.cli init-db --seed     # Initialize tables + load seeds/opsc_aso.json
python -m backend.cli seed <path.json>   # Idempotently load/update any exam seed
python -m backend.cli stats              # Print row counts per table
python -m backend.cli reset-db --yes     # Wipe & recreate local SQLite DB
```

---

## Switching or Adding Another Exam

1. Create a JSON seed following the structure of `seeds/opsc_aso.json` (`exam`, `syllabus`, optional `cards`, `pyqs`, `source_profiles`).
2. Import it via `python -m backend.cli seed seeds/my_exam.json` or paste/upload it in **`/admin` → Exams**.
3. Click **Activate** in **`/admin` → Exams** — the entire app (syllabus tree, timers, negative marking, sectional cutoffs, planner weights, prep guide, cards, and PYQs) switches dynamically.

---

## Data Model Extensions

In addition to the core relational schema, the implementation includes lightweight operational columns for data integrity and offline sync:
- `syllabus_nodes.paper_code`: denormalized from the ancestor paper node for fast paper-level queries.
- `pyqs.content_hash`: unique per `(exam_id, content_hash)` to prevent duplicate imports.
- `review_logs.client_review_id`: unique client-generated UUID making offline IndexedDB batch sync strictly idempotent.
- `study_plans.focus_weights_json`: stores optional per-paper priority multipliers used during generation and rebalancing.

---

## Production Deployment

See [DEPLOY.md](DEPLOY.md) for exact ₹0/month deployment steps on **Vercel Hobby + Neon Postgres**.
