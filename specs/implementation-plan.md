# Vibe Cost Radar — Implementation Plan

## Problem
Build a Django + React app that tracks pricing for LLM coding assistants and LLM APIs, stores historical/latest pricing details, refreshes weekly, and presents clear comparison views.

## Assumptions
- MVP uses only the LiteLLM pricing catalog and OpenRouter catalog/ranking data.
- No scraping, no provider website crawling, and no Helicone in MVP.
- Backend and frontend will live in one repo with separate app directories.
- Local development must run reproducibly through Docker Compose.
- Subscription pricing is included only when source-backed by an official API, machine-readable public endpoint, or a curated seed file.

## MVP definition
- Include two pricing categories: model token pricing and subscription/membership pricing.
- Sync model token pricing automatically from LiteLLM and OpenRouter.
- Include subscription/membership pricing only when the data is source-backed.
- Store model names, providers, input/output token prices, context windows, source URLs, freshness, membership prices, usage limits, restrictions, and last verified dates.
- Default the API and dashboard to the Top 50 most-used models instead of showing everything.
- Define "most-used" as OpenRouter weekly usage ranking when available, with a clearly labeled fallback when it is not.
- Read-only API for the frontend.
- React UI with separate token pricing and subscription pricing sections.

## Architecture
- **Backend:** Django, Python, and Django REST Framework if needed for API endpoints.
- **Frontend:** React + Vite.
- **Database:** SQLite only for the MVP.
- **Local runtime:** Docker and Docker Compose with separate backend and frontend services.
- **State and sync:** simple local SQLite persistence; no Redis, Celery, or PostgreSQL.
- **UI/data fetching:** TanStack Query for API state and table rendering.
- **Repo shape:** single repo, two local services, shared API contract.

## Backend phases
### Phase 1
- Scaffold Django project and pricing app.
- Add core models for providers, models, model pricing snapshots, usage rank fields, subscription plans, and source metadata.
- Add admin access for reviewing synced data.
- Add local Docker and Docker Compose setup for reproducible development.

### Phase 2
- Implement source adapters for LiteLLM and OpenRouter catalogs.
- Add a curated seed ingestion path for subscription plans from JSON/YAML.
- Normalize token pricing, membership pricing, and usage ranking into consistent fields.
- Persist raw source references, last_verified_at, and sync provenance for traceability.

### Phase 3
- Expose REST endpoints for list/detail/comparison use cases.
- Add `top=50` behavior and fallback ranking selection.
- Add filtering/sorting for pricing type and freshness.

### Phase 4
- Add a lightweight scheduled sync path that can later be replaced by hosted automation.
- Add retry/error reporting so failed source syncs are visible.

## Frontend phases
### Phase 1
- Scaffold React app and shared API client.
- Build a pricing table that defaults to Top 50 models.
- Add input/output cheapest and most expensive highlighting.
- Add a second subscription plans section that only shows source-backed plans.

### Phase 2
- Add visual comparison charts for token and membership pricing.
- Add "Show all models" toggle only if the data model and API are already stable.

### Phase 3
- Add filters, search, and source/freshness indicators.
- Add mobile-friendly layout and empty/error states.

## Data model proposal
- **Provider**: name, category, official URL, description.
- **Model**: provider FK, canonical model name, display name, context window, active flag, source URLs.
- **ModelPricingSnapshot**: model FK, input token price, output token price, currency, source URL, source type, freshness timestamp.
- **UsageRanking**: model FK, usage rank, rank source (`openrouter_weekly`, `openrouter_fallback_order`, `manual_allowlist`), rank label, rank window start/end, last observed at.
- **SubscriptionPlan**: provider FK, plan name, plan type, monthly price, annual price, usage limits, restrictions, source URL, source type (`official_api`, `machine_readable_endpoint`, `manual_seed`), last_verified_at, freshness timestamp, active flag.
- **SourceSyncLog**: source name, source URL, sync status, synced at, error details, raw payload pointer, manual_curation flag.

## API endpoint proposal
- `GET /api/models/?top=50` — defaults to Top 50 token-priced models when `top` is omitted or set to `50`.
- `GET /api/models/:id/`
- `GET /api/subscription-plans/`
- `GET /api/subscription-plans/:id/`
- `GET /api/providers/`
- `GET /api/pricing/latest/?top=50`
- `GET /api/pricing/comparisons/?top=50`
- `GET /api/pricing/history/?model_id=...`
- `GET /api/metadata/sources/`
- Response payload includes rank source, rank value, usage window, fallback marker, and subscription source type.

## Weekly sync strategy
- Run a scheduled refresh job once per week.
- Sync LiteLLM first for canonical token pricing and model metadata.
- Sync OpenRouter second for supplemental pricing and weekly usage ranking.
- Load subscription plans only from approved source-backed inputs.
- Normalize source data into the same schema before saving.
- Keep the previous snapshot/history so changes are auditable.
- Flag stale or failed source syncs in logs/admin instead of silently ignoring them.
- Keep the MVP sync mechanism local and simple; no background worker infrastructure.

## Risks and limitations
- LiteLLM and OpenRouter schemas may change and require adapter updates.
- Weekly usage rank coverage may be incomplete, forcing fallback ordering.
- Fallback allowlists and OpenRouter ordering are less authoritative than weekly usage ranking.
- Subscription pricing coverage may be sparse because many tools do not expose official machine-readable plans.
- Manual seed files can drift unless last_verified_at is maintained.
- Some models may have partial or missing membership data, so comparisons need clear labeling.
- SQLite is lightweight and simple, but it is not ideal for concurrent write-heavy sync workloads.
- Cached/stale data could make rankings inaccurate if refreshes fail.

## Exact Phase 1 files to create later
- `backend/manage.py`
- `backend/config/__init__.py`
- `backend/config/settings.py`
- `backend/config/urls.py`
- `backend/pricing/__init__.py`
- `backend/pricing/apps.py`
- `backend/pricing/admin.py`
- `backend/pricing/models.py`
- `backend/pricing/serializers.py`
- `backend/pricing/views.py`
- `backend/pricing/urls.py`
- `backend/pricing/sources/litellm.py`
- `backend/pricing/sources/openrouter.py`
- `backend/pricing/seed_data/subscription_plans.json`
- `backend/pricing/services.py`
- `backend/pricing/migrations/0001_initial.py`
- `backend/Dockerfile`
- `frontend/Dockerfile`
- `docker-compose.yml`
- `.dockerignore`
- `frontend/package.json`
- `frontend/vite.config.*`
- `frontend/src/main.*`
- `frontend/src/App.*`
- `frontend/src/api/client.*`
- `frontend/src/components/TopModelsTable.*`
- `frontend/src/components/PricingBadge.*`
- `frontend/src/components/RankSourceLabel.*`
- `frontend/src/components/SubscriptionPlansSection.*`
- `frontend/src/styles/*`

## First safe implementation step
- Create the repository scaffold, Docker Compose local dev setup, and the normalized token/subscription/ranking data models before adding any sync or UI logic.

## Work breakdown
1. Scaffold backend and frontend folders.
2. Define the normalized token, subscription, and ranking schema.
3. Add LiteLLM and OpenRouter source adapters plus subscription seed loading.
4. Expose read-only API endpoints with Top 50 default behavior.
5. Build the token pricing table and subscription plans section.
6. Add lightweight local sync handling and failure visibility.
