# AI Usage Analytics Dashboard

Internal analytics dashboard for AI request volume, token usage, cost, and error rate.

## What Is Included

- Seeded synthetic data generator
- Re-runnable database loader
- Historical pricing model
- Auth-protected FastAPI backend
- React dashboard with shared filters in the URL
- Summary cards, time series, breakdown, and activity log
- Cursor-based pagination for activity

## Tech Stack

- Frontend: React + Vite
- Backend: FastAPI
- Database: PostgreSQL
- Charts: Recharts

## Local Setup

### 1) Install dependencies

Backend:

```bash
cd backend
pip install -r requirements.txt
```

Frontend:

```bash
cd frontend
npm install
```

### 2) Configure the database

Set `DATABASE_URL` in the backend environment, for example:

```bash
DATABASE_URL=postgresql+psycopg://postgres:password@localhost:5432/ai_usage
```

### 3) Create tables

```bash
python backend/create_tables.py
```

### 4) Create the demo user

```bash
python backend/scripts/create_demo_user.py
```

Demo credentials:

- Email: `demo@example.com`
- Password: `Demo@123`

### 5) Generate synthetic data

```bash
python backend/scripts/generate_data.py --events 100000 --seed 42
```

This writes `backend/data/usage_events.jsonl`.

### 6) Load data into PostgreSQL

```bash
python backend/scripts/load_data.py
```

Run it again safely if needed. The loader is idempotent at the event level and skips duplicate `event_id` values.

### 7) Start the backend

```bash
uvicorn app.main:app --reload
```

Run this from the `backend` directory.

### 8) Start the frontend

```bash
npm run dev
```

Run this from the `frontend` directory.

## Event Schema

Each synthetic event contains:

- `event_id`
- `user_id`
- `model`
- `provider`
- `timestamp`
- `status`
- `prompt_tokens`
- `completion_tokens`

I split the data into three tables:

- `users` for authentication and ownership
- `models` for provider/model metadata
- `model_prices` for historical pricing windows
- `usage_events` for the raw event stream

That structure keeps the event rows small and makes time-based pricing possible without hard-coding current prices into the data.

## Generator Notes

The generator is seeded and deterministic.

It intentionally avoids uniform randomness:

- weekdays are busier than weekends
- a small set of users generates most traffic
- token sizes vary with small, medium, large, and outlier requests
- a small number of event IDs are duplicated
- a small number of events have null token counts

The output is spread across 90 days so the 7, 30, and 90 day filters are meaningful.

## Loader Notes

The loader:

- reads the JSONL file in bulk
- creates users from the synthetic `user_id` values
- inserts models and historical pricing rows
- skips duplicate `event_id` values before insert
- uses `ON CONFLICT DO NOTHING` as a second safety layer

This means loading the same file twice should not double the row count.

## Historical Pricing

Pricing is modeled in `model_prices` with an effective date range:

- `effective_from`
- `effective_to`
- `input_price_per_1m`
- `output_price_per_1m`

The backend uses a SQL `LATERAL` join to select the correct price row for each event based on the event timestamp.

That matters because prices change over time. A March request is costed at March rates, not at today’s rate.

## Null Token Handling

Some synthetic events intentionally have `NULL` prompt tokens or `NULL` completion tokens.

In aggregation:

- null values are treated as `0`
- totals remain valid
- the dashboard does not break on missing token values

## Duplicate Event Handling

Some duplicate `event_id` values are intentionally generated.

The loader handles this by:

- deduplicating in memory before insert
- relying on the unique `event_id` constraint in the database

This keeps the pipeline safe even if the source file contains repeated IDs.

## Time Zone Decision

All event timestamps are stored and queried in UTC.

That keeps date filtering consistent and avoids ambiguous day boundaries when aggregating metrics.

## Dashboard Behavior

### Shared filter state

The dashboard keeps `days` and `model_id` in the URL query string.

That means:

- the same link reproduces the same view
- browser back/forward works as expected
- all widgets stay in sync

### Out-of-order responses

The dashboard cancels stale requests with `AbortController` when filters change quickly.

That prevents old responses from overwriting newer ones.

### Per-widget loading and empty states

Each widget has its own loading/error/empty handling.

That way, one slow panel does not blank the whole page.

### Activity pagination

The activity log uses cursor-based pagination on `usage_events.id` instead of OFFSET pagination.

That scales better for larger logs and keeps page fetches predictable.

## Additional Metric

The extra metric is **Avg Tokens / Request**.

Why it is useful:

- it gives a quick sense of request size
- it helps distinguish high volume, small request periods from fewer large requests
- it is easy to compare across date ranges and models

## Performance Notes

The repository is designed to handle large synthetic datasets, including at least 100,000 events.

The load path is bulk-oriented rather than row-by-row ORM insertion.

Measured on this machine:

```text
Loaded 100,000 events in 12.9 seconds on my machine.
```

## Trade-offs and Known Weaknesses

- The time series currently uses daily buckets for the supported date ranges.
- The dashboard is intentionally simple on the visual side to prioritize correctness.
- The README still needs a real measured load-time statement before final submission.
- A production system would likely separate data generation, loading, and analytics verification into more formal test steps.

## Useful Commands

Backend:

```bash
python backend/scripts/generate_data.py --events 100000 --seed 42
python backend/scripts/load_data.py
python backend/scripts/create_demo_user.py
python backend/create_tables.py
uvicorn app.main:app --reload
```

Frontend:

```bash
npm run dev
npm run build
```

## Submission Checklist

- root `README.md`
- working seed account
- generator and loader commands documented
- historical pricing explained
- duplicate and null handling explained
- timezone choice explained
- additional metric explained
- stale response handling explained
- measured load time added
- git commits
- 3 to 5 minute screen recording
