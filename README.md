# PantryPal

![CI](https://github.com/SebCas07/pantryPal/actions/workflows/ci.yml/badge.svg)

PantryPal tracks the food in your kitchen, warns you before it expires, suggests recipes that use what you already have, and keeps a shopping list that fills itself when you run out.

| | |
|---|---|
| **Live app:** | https://pantrypal-web-670254981113.us-central1.run.app |
| **API health:** | https://pantrypal-api-670254981113.us-central1.run.app/api/health |
| **Jira Board** | https://tiancas07.atlassian.net/jira/software/projects/PAN/boards/3 |
| **Confluence space** | https://tiancas07.atlassian.net/wiki/spaces/PP/overview |

--- 

## Contents
1. [Features](#features)
2. [Tech stack](#tech-stack)
3. [Architecture](#architecture)
4. [Running locally](#running-locally)
5. [Configuration](#configuration)
6. [Testing](#testing)
7. [CI/CD pipeline](#cicd-pipeline)
8. [Cloud Deployment](#cloud-deployment)
9. [API reference](#api-reference)
10. [Project management and Git workflow](#project-management-and-git-workflow)
11. [AI-assisted development](#ai-assisted-development)
12. [Security](#security)
13. [Known limitations and next steps](#known-limitations-and-next-steps)
 
---

## Features 

**MVP (Sprint 1)**

- **Pantry inventory:** add, edit, delete items with a quantity, category, and expiration date (PAN-4, 5, 6).
- **Search and filter** by name, category or expiry status (PAN-7).
- **Expiration tracking:** color-coded labels, items sorted soonest first, expired items flagged on a dashboard, and a "use soon" list (PAN-8, 9, 10, 11).

**Enhancements beyond the MVP (Sprint 2)**
- **Recipe suggestions:** from [TheMealDB](https://www.themealdb.com/), ranked by how many of your pantry items each recipe uses (PAN-12).
- **Use it before you lose it:** recipes that use soon-to-expire items rank first and are highlighted (PAN-13).
- **Recipe details:** the full ingredient list with a check-mark on what you already have, plus instructions and video links (PAN-14). 
- **Smart shopping List:** items are added automatically when they run out (PAN-15). You can add your own (PAN-16), and ticking an item off moves it straight into the pantry (PAN-17).
- **Low-stock reminders:** set a "low stock at" amount per item, and it goes on the shopping list when the quantity drops to that amount (PAN-18).
- **Input hints:** suggestions and examples for item names and units (PAN-89, added after usability testing).

**Production hardening (Sprint 3)**
- CI on every push, automatic deployment on merge to `main`, secrets in Google Secret Manager, and versioned database migrations (PAN-20, 22, 90).

---

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, served by nginx |
| Backend | Python 3.12, Flask 3, Flask-SQLAlchemy, gunicorn |
| Database | PostgreSQL 16 (Cloud SQL in production), SQLite for local runs and tests |
| Migrations | Flask-Migrate (Alembic) |
| External API | TheMealDB (free tier) |
| Containers | Docker, docker-compose |
| Cloud | Google Cloud Run, Cloud SQL, Artifact Registry, Secret Manager |
| CI/CD | GitHub Actions, Workload Identity Federation |
| Testing | pytest (40+ tests), CI build and migration checks |
| AI tools | Claude, GitHub Copilot |
| Project management | Jira (3 sprints), Confluence |

---

## Architecture

```
Browser
  │
  ▼
pantrypal-web  (Cloud Run: React build served by nginx)
  │  /api/*  is forwarded by nginx (API_UPSTREAM)
  ▼
pantrypal-api  (Cloud Run: Flask + gunicorn)
  │  runs migrate_db.py on startup, then serves the API
  ├──► Cloud SQL PostgreSQL (pantrypal-db), via the Cloud SQL socket
  ├──► Secret Manager (DB_PASS)
  └──► TheMealDB (recipes, cached for 1 hour)
```

**Backend layout**

| File | Responsibility |
|---|---|
| `backend/app/__init__.py` | App factory: config, database, migrations, CORS, blueprints |
| `backend/app/models.py` | `Item` and `ShoppingItem` models, expiry status and low-stock logic |
| `backend/app/routes.py` | Pantry items, categories, dashboard |
| `backend/app/recipes.py` | Recipe suggestions and details (TheMealDB) |
| `backend/app/shopping.py` | Shopping list: auto-add, manual add/remove, check off into the pantry |
| `backend/app/config.py` | Builds the database URL from environment variables and the secret |
| `backend/migrate_db.py` | Brings any database up to date before the app starts |
| `backend/migrations/` | Versioned schema changes (Alembic) |

**Key architecture decisions** (the full reasoning is in the Confluence Decision Log)
- **nginx proxies `/api`** so the browser talks to a single origin. Production needs no CORS setup, and the same image works locally and on Cloud Run. 
- **Each concern has its own blueprint** (items, recipes, shopping), which keeps files small and testable.
- **Flask-Migrate replaced `db.create_all()`** once the schema started changing. A model change becomes a reviewed, versioned script that every environment applies the same way. 
- **Secrets never live in code or plain environment variables in production.** The app assembles the database URL from non-secret settings plus a Secret Manager password.
- **Keyless deployment:** GitHub Actions signs in to Google Cloud with Workload Identity Federation, limited to this repository, so no service account key exists.

---

## Running locally

### With Docker (recommended)

PantryPal runs as three services: Postgres, the API and the web app. Each application service has its own Dockerfile (`backend/Dockerfile`, `frontend/Dockerfile`), and **`docker-compose.yml` in the repository root** starts everything:
 
```bash
docker compose up --build
```
 
| Service | URL |
|---|---|
| Web app | http://localhost:3000 |
| API | http://localhost:5000/api/health |
 
When the backend container starts, it runs database migrations, then gunicorn. Data is kept in the `pgdata` volume between restarts. Stop with `docker compose down`; add `-v` to also delete the data.
 
**Tested on:** Windows 11 (Docker Desktop) and Linux (Ubuntu, on every CI run).
 
### Without Docker
 
```bash
# Backend (uses SQLite by default)
cd backend
python -m venv .venv
source .venv/Scripts/activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python migrate_db.py                 # create or upgrade the database
python wsgi.py                       # http://127.0.0.1:5000
 
# Frontend (second terminal)
cd frontend
npm install
npm run dev                          # http://localhost:5173 (proxies /api to Flask)
```
 
### Database migrations
- Apply migrations: `python migrate_db.py`. This also runs automatically when the container starts.
- After changing a model: run `flask --app wsgi db migrate -m "describe the change"`, **read the generated file** in `migrations/versions/`, then run `python migrate_db.py`.
 
---
 
## Configuration
 
All configuration comes from environment variables. See `.env.example`.
 
| Variable | Used by | Purpose |
|---|---|---|
| `DATABASE_URL` | Local, Docker | Full database URL. Takes priority when set. |
| `INSTANCE_CONNECTION_NAME` | Cloud Run | Cloud SQL instance to connect to through its socket |
| `DB_USER`, `DB_NAME` | Cloud Run | Database user and name |
| `DB_PASS` | Cloud Run | **Secret Manager reference**, never a plain value |
| `CORS_ORIGINS` | API | Allowed origins (default `*`) |
| `USE_SOON_DAYS` | API | Days that count as "use soon" (default 3) |
| `PORT` | Both containers | Port to listen on (Cloud Run sets it; default 8080) |
| `API_UPSTREAM` | Web container | Where nginx forwards `/api` |
 
---
 
## Testing
 
```bash
cd backend
python -m pytest -v
```
 
The suite (40+ tests) covers:
- item create, read, update and delete, validation, sorting and filtering,
- expiry status buckets and the dashboard,
- recipe ranking, expiry weighting, ingredient matching, and the 404 and 502 errors. **TheMealDB is replaced with fake data, so tests never call the internet.**
- shopping list auto-add, duplicates, check-off into the pantry and low-stock rules,
- database URL building from environment variables and the secret.
 
Tests run against an in-memory SQLite database, so they finish in about a second.
 
---
 
## CI/CD pipeline
 
Defined in [`.github/workflows/ci.yml`](.github/workflows/ci.yml).
 
```
push / pull request
  ├─ backend-tests   pytest + "migrations match the models" check
  ├─ frontend-build  npm ci + npm run build
  └─ build-images    docker build both images + start the API image and check /api/health
         │  (only if all of the above pass, and only on main)
         ▼
     deploy          build and push images tagged with the commit SHA
                     → gcloud run deploy (API, then web)
                     → check /api/health on both live URLs
```
 
- **Every push and PR** runs the tests, build and image checks. Branch protection on `main` requires them to pass before merging.
- **Every merge to `main`** deploys automatically. The deploy job depends on all checks passing, so a failing test means nothing ships.
- **Failures are handled:** if any check fails, the deploy is skipped. If the live site doesn't answer after deploying, the run fails and shows red. Each image is tagged with its commit, so any live version can be traced back.
- **Keyless sign-in:** GitHub proves its identity to Google with a short-lived token (Workload Identity Federation). The deployer service account can only deploy Cloud Run, push to this repository's images and act as the runtime account.
 
---
 
## Cloud deployment
 
| Resource | Name |
|---|---|
| Project / region | `pantrypal-515522` / `us-central1` |
| Web service | Cloud Run `pantrypal-web` |
| API service | Cloud Run `pantrypal-api`, connected to Cloud SQL |
| Database | Cloud SQL PostgreSQL 16 `pantrypal-db` |
| Images | Artifact Registry `pantrypal` |
| Secret | Secret Manager `pantrypal-db-password` |
 
Normal deployments happen automatically on merge to `main`. The one-time setup, the manual emergency deploy steps, and a log of every deployment problem and fix are in [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md).
 
---
 
## API reference
 
| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | Liveness check |
| GET | `/api/categories` | Allowed item categories |
| GET | `/api/items?q=&category=&status=` | Pantry items, soonest-expiring first, with optional filters |
| POST | `/api/items` | Create an item |
| GET / PUT / DELETE | `/api/items/<id>` | Read, partially update or delete an item |
| GET | `/api/dashboard` | Counts per expiry status plus the "use soon" list |
| GET | `/api/recipes/suggestions` | Recipes ranked by pantry and expiring ingredients |
| GET | `/api/recipes/<meal_id>` | Recipe details, with ingredients marked if in the pantry |
| GET / POST | `/api/shopping-list` | List or add shopping items |
| DELETE | `/api/shopping-list/<id>` | Remove a shopping item |
| POST | `/api/shopping-list/<id>/purchase` | Check an item off and move it into the pantry |
 
---
 
## Project management and Git workflow
 
- **Jira:** three sprints with user stories, tasks and time tracking:
  - **Sprint 1 (MVP):** inventory, expiry tracking, Docker, first Cloud Run deploy.
  - **Sprint 2 (Features):** recipes, shopping list, low stock, migrations, input hints.
  - **Sprint 3 (Production):** CI, Secret Manager, continuous deployment.
 
  Our sprint order put features before CI/CD; the course outline suggests CI/CD first. All required work was completed, and the reasoning is in Confluence.
- **Confluence:** project overview, a report and retrospective for each sprint, the Decision Log, Deployment Notes and AI Usage.
- **Branches:** every story or task gets its own branch named after its Jira key (`feature/PAN-14-recipe-details`, `chore/PAN-22-secret-manager`).
- **Commits** start with the Jira key and say what changed and why (`PAN-17 feat(api): check off a shopping item and move it into the pantry`).
- **Pull requests:** `main` is protected. Every change is merged by PR, CI must pass, and PRs are reviewed before merging (review comments on the PR's **Files changed** tab).
 
---
 
## AI-assisted development
 
AI tools were used throughout, and every AI-produced piece was reviewed, tested and usually adapted before merging. The full log with before-and-after code is in [`docs/AI_USAGE.md`](docs/AI_USAGE.md).
 
| Tool | Used for |
|---|---|
| **Claude** | Turning the project plan into a starter scaffold. Sprint and branch planning mapped to Jira. Backend features (recipes, shopping list, migrations, secret-based config), tests, and the CI/CD workflow. Step-by-step Google Cloud setup. Debugging. Drafting documentation. |
| **GitHub Copilot** | Inline completions while building each feature branch in VS Code, and test suggestions |
 
**How AI-generated code is marked:** files and functions that came from an AI tool start with a comment naming the tool and the story, plus what I changed. For example:
```python
# AI-assisted: drafted with Claude (PAN-12/13/14), reviewed and adapted. See docs/AI_USAGE.md.
```
 
### Example 1: AI-generated feature logic (PAN-13)
Claude proposed weighting recipes by how soon their ingredients expire:
```python
# How much each pantry item counts toward a recipe's score, by expiry status.
WEIGHTS = {"use_soon": 3, "this_week": 2}
...
entry["score"] += WEIGHTS.get(status, 1)
ranked = sorted(found.values(), key=lambda r: (-r["score"], -len(r["uses"]), r["name"]))
```
**What I changed:** I adapted it to my existing function names and test helpers. During review I also caught that the sort still ignored the score and fixed a `KeyError` typo, and the new tests confirmed both fixes.
 
### Example 2: AI-assisted debugging in production (PAN-22)
**Symptom:** the new Cloud Run revision wouldn't start (`failed to start and listen on PORT=8080`).
**Process:** reading the revision's logs with AI guidance showed two separate causes in turn:
1. The Dockerfile only copied `app/` and `wsgi.py`, so `migrate_db.py` and `migrations/` were missing. Fixed by adding two `COPY` lines, plus a CI smoke test so it can't happen again.
2. The autogenerated migration dropped a table that only existed on my laptop:
```python
# before (autogenerated)
op.drop_table('shopping-items')
# after
op.execute('DROP TABLE IF EXISTS "shopping-items"')
```
 
### Example 3: where AI got it wrong
The AI-generated nginx configuration from Sprint 1 included `proxy_set_header Host $host;`. It worked in Docker, but on Cloud Run it made nginx send `/api` requests back to the website itself, an infinite loop that ended in "Rate exceeded". **Lesson:** AI-generated configuration needs testing in the real target environment, not just locally.
 
### What I learned about working with AI
- It's fastest with a small, specific task and the exact error message.
- Generated code assumed things about my code (function names, test fixtures, file layout) that weren't true. Reading it before pasting saved time.
- Autogenerated migrations and configuration need the most careful review.
 
---
 
## Security
- **No production credentials in the repository.** The Cloud SQL password lives only in Google Secret Manager and was rotated to a random value when it moved there.
- The password `pantrypal` in `docker-compose.yml` is for the **local development** database only. It never leaves your machine.
- `.env` is ignored by Git, and `.env.example` documents the variables without values.
- GitHub Actions has **no stored Google key**. Deployment uses short-lived tokens that only this repository can obtain.
 
---
 
## Known limitations and next steps
- TheMealDB's free tier only matches simple ingredient names ("Milk" matches, "Organic 2% milk" may not). The input hints steer users toward names that match.
- The recipe cache is per server process. A shared cache (for example Redis) would help if the API scaled to many instances.
- Single-user: there are no accounts yet. Next steps would be sign-in and per-household pantries.
 
---
 
**Author:** Sebastian Castro, Modern Technologies final project.