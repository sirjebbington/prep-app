# Deployment Guide — ₹0/Month on Vercel Hobby + Neon Postgres

This guide walks through local development (SQLite) and zero-cost cloud production deployment using **Vercel Hobby** (FastAPI serverless backend + Vite PWA static frontend) and **Neon Postgres** (managed PostgreSQL free tier).

---

## 1. Local Development Setup (SQLite)

### Prerequisites
- Python **3.11+**
- Node.js **18+** and `npm`

### Steps

```bash
# 1. Create and activate Python virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install backend dev + CLI ingestion dependencies
pip install -r backend/requirements-dev.txt -r scripts/requirements.txt

# 3. Copy environment template (defaults to local_dev.db, Learner PIN 123456, Admin PIN 999999)
cp .env.example .env

# 4. Initialize database tables and seed the full OPSC ASO profile
python -m backend.cli init-db --seed

# 5. Generate PWA PNG icons (pure Python stdlib, no Pillow needed)
python scripts/make_icons.py

# 6. Start FastAPI backend on port 8000
uvicorn backend.main:app --reload --port 8000
```

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api/*` requests directly to `http://127.0.0.1:8000`.
- Default Learner PIN: `123456`
- Default Admin PIN: `999999` (unlocks `/admin`)

### Verify Locally Before Deploying
```bash
# Run full backend test suite
pytest -q

# Verify idempotent seeding
python -m backend.cli stats > /tmp/a.txt
python -m backend.cli seed seeds/opsc_aso.json
python -m backend.cli stats > /tmp/b.txt
diff /tmp/a.txt /tmp/b.txt   # Expect empty output (zero diff)

# Verify frontend TypeScript + PWA production build
cd frontend && npm run build
ls dist/sw.js dist/manifest.webmanifest
```

---

## 2. Provision Neon Postgres (Free Tier — ₹0/month)

1. Sign up at [neon.tech](https://neon.tech) and create a new project (e.g., `exam-prep-pwa`).
2. **Region:** Select **AWS Asia Pacific (Singapore) — `ap-southeast-1`**.
   - Neon does not currently offer an India region; Singapore gives the lowest latency from Odisha/India and matches the `"regions": ["sin1"]` setting in `vercel.json`.
3. From the Neon dashboard, copy the **Pooled connection string** (ends with `?sslmode=require`). It looks like:
   ```
   postgresql://neondb_owner:YOUR_PASSWORD@ep-xxxx-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require
   ```
   > `backend/db.py` automatically normalizes `postgres://` and `postgresql://` URLs to `postgresql+psycopg://` and uses `NullPool` on Vercel serverless functions.
4. Initialize the production schema and seed OPSC ASO once from your laptop:
   ```bash
   DATABASE_URL="postgresql://neondb_owner:...@ep-xxxx-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require" \
     python -m backend.cli init-db --seed
   ```
   Confirm row counts:
   ```bash
   DATABASE_URL="postgresql://..." python -m backend.cli stats
   ```

---

## 3. Deploy to Vercel Hobby (₹0/month)

1. Make sure PWA icons are generated and committed (`python scripts/make_icons.py` writes `frontend/public/icons/*.png`), then push the repository to a private or public GitHub repository.
2. Log in to [vercel.com](https://vercel.com) → **Add New → Project** → import your GitHub repo.
3. **Project Settings:**
   - **Framework Preset:** `Other`
   - **Root Directory:** `.` (repository root — `vercel.json` handles both `frontend/dist` and `api/index.py`)
   - Leave Build Command / Output Directory / Install Command as detected from `vercel.json`:
     - `buildCommand`: `cd frontend && npm install && npm run build`
     - `outputDirectory`: `frontend/dist`
     - `functions`: `api/index.py` with `includeFiles: "backend/**"` and `maxDuration: 30`
     - `rewrites`: `/api/(.*)` → `/api/index`, `/(.*)` → `/index.html`
4. **Generate a strong `SESSION_SECRET`** locally:
   ```bash
   python3 -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
5. Add the following **Environment Variables** in Vercel (Production & Preview):

   | Variable | Value | Notes |
   |---|---|---|
   | `DATABASE_URL` | `postgresql://...?sslmode=require` | Neon pooled connection string |
   | `LEARNER_PIN` | Your custom 6-digit PIN | Must **not** be default `123456` on Vercel |
   | `ADMIN_PIN` | Your custom 6-8 digit PIN | Must **not** be default `999999` on Vercel |
   | `SESSION_SECRET` | Output of `secrets.token_urlsafe(48)` | Must **not** be default on Vercel |
   | `APP_TZ` | `Asia/Kolkata` | Used for daily planner, streak & countdown |
   | `COOKIE_SECURE` | `true` | Required for HTTPS cookie security |
   | `AUTO_INIT_DB` | `false` | Schema is already initialized on Neon |

   > **Security guard:** `backend/config.py` intentionally refuses to boot on Vercel (`VERCEL` env set) if `SESSION_SECRET`, `LEARNER_PIN`, or `ADMIN_PIN` are still set to default values.
6. Click **Deploy**.

### Post-Deploy Verification & PWA Install
1. Visit `https://<your-app>.vercel.app/api/health` → expect `{"ok": true}`.
2. Visit `https://<your-app>.vercel.app/` → enter your `LEARNER_PIN` or `ADMIN_PIN`.
3. **Install as a standalone PWA:**
   - **Android (Chrome):** Open menu `⋮` → **Install app** (or **Add to Home screen**).
   - **iPad / iPhone (Safari):** Tap **Share** icon → **Add to Home Screen**.
4. Verify offline mode: open Today + Cards once online so IndexedDB caches the snapshot, switch on Airplane Mode, complete a flashcard review (notice `Offline · 1 queued`), reconnect, and confirm it auto-flushes to `Synced`.

---

## 4. Running Local Batch Ingestion & PYQ Import Against Production Neon

You never need to pay for LLM APIs or heavy cloud cron workers — run the CLI tools locally on your laptop pointing at your Neon database:

```bash
export DATABASE_URL="postgresql://neondb_owner:...@ep-xxxx-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require"

# Option A: Using local Claude CLI subscription (₹0 extra API billing)
python scripts/ingest.py --exam opsc-aso --days 14 --provider claude-cli

# Option B: Generate a markdown brief to paste into any AI chat (₹0)
python scripts/ingest.py --exam opsc-aso --days 14 --provider brief
# Paste staging/brief_opsc-aso_YYYYMMDD.md into your AI chat, save JSON to staging/output.json, then:
python scripts/ingest.py --exam opsc-aso --import-json staging/output.json

# Option C: Import verified PYQ CSV/JSON directly into Neon
python scripts/import_pyq.py --exam opsc-aso --file path/to/opsc_aso_2022.csv --dry-run
python scripts/import_pyq.py --exam opsc-aso --file path/to/opsc_aso_2022.csv
```

Staged flashcards appear in **`/admin` → Inbox** (`pending_review`) for one-click approval on phone or tablet.

---

## 5. Free-Tier Limits & Cost Summary (₹0/month)

- **Vercel Hobby (Free):** Intended for personal, non-commercial study use. Includes 100 GB bandwidth/month, serverless Python functions up to 30s duration (configured in `vercel.json`), and automatic HTTPS.
- **Neon Free Tier:** 0.5 GB storage (~100,000+ flashcards and years of review logs), automatic scale-to-zero after 5 minutes of inactivity. First request after idle may see a brief 1–2 second cold start; subsequent requests in the study session are fast.

---

## 6. Operations: Backups, PIN Rotation & Troubleshooting

### Database Backup (`pg_dump`)
```bash
pg_dump "$DATABASE_URL" --format=custom --file="backup_$(date +%Y%m%d).dump"
```

### Rotating PINs or Signing Secret
1. Update `LEARNER_PIN`, `ADMIN_PIN`, or `SESSION_SECRET` in Vercel → Project Settings → Environment Variables.
2. Trigger a **Redeploy**. Changing `SESSION_SECRET` immediately invalidates all existing 30-day session cookies (everyone re-enters their PIN).

### Troubleshooting
- **401 immediately after login locally:** Ensure `COOKIE_SECURE=false` in `.env` when using `http://localhost`.
- **403 `Missing or invalid X-Requested-With header`:** Direct `curl` calls to non-GET endpoints (except `/api/auth/login`) must include `-H "X-Requested-With: prep-app"`.
- **404 `No active exam`:** Run `python -m backend.cli init-db --seed` against the configured `DATABASE_URL`.
- **Vercel Python runtime dependency error:** Ensure no root `pyproject.toml` exists; Vercel reads runtime packages from root `requirements.txt` and Python version from `.python-version` (`3.12`).
