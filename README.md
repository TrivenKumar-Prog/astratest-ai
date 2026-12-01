# AstraTest AI — AI Quality Engineering & LLM Evaluation Platform

A full-stack portfolio application for designing prompt test suites, running repeatable evaluations, and reviewing quality regressions in AI-generated responses.

> **Current implementation boundary:** the response provider is deterministic mock logic and the evaluator uses expected-keyword overlap. This is a working baseline for the end-to-end workflow, not a live LLM integration, semantic judge, or production certification system. A real provider and stronger evaluation metrics are planned extension points.

## Product capabilities

- User registration, login, logout, and protected application routes.
- Per-account data isolation for suites and test runs.
- Dashboard metrics: suites, test cases, runs, pass count, fail count, pass rate.
- Create, view, edit, and delete test suites.
- Add and delete prompt test cases with comma-separated expected keywords.
- Execute an entire suite against the deterministic mock response provider.
- Inspect run-level and case-level scores, statuses, expected keywords, and actual responses.
- Evaluation history and account settings.

## Frontend pages and browser routes

| Route | Page | User actions |
|---|---|---|
| `/register` | Create account | Enter name, email, password; account is created and signed in |
| `/login` | Sign in | Authenticate with email and password |
| `/dashboard` | Quality overview | View suite/case/run totals, pass rate, recent runs |
| `/test-suites` | Test suites | Browse suites and open one |
| `/test-suites/new` | Create suite | Create a named suite and description |
| `/test-suites/{id}` | Suite workspace | Add prompts, view cases, delete cases, run suite |
| `/test-runs` | Execution history | Browse all previous runs |
| `/test-runs/{id}` | Execution report | Inspect each result, score, pass/fail status and response |
| `/evaluations` | AI evaluations | Browse evaluation run history |
| `/settings` | Account settings | View account details and log out |

All application pages except `/login` and `/register` require a valid session. Unauthenticated visits redirect to `/login`.

## End-to-end happy flows

### Registration and login
1. Visitor opens `/register`.
2. Enters name, valid email, and password (minimum eight characters).
3. Backend checks for an existing email, hashes the password using PBKDF2-HMAC-SHA256, creates the account, and issues an HTTP-only session cookie.
4. Frontend loads `/api/auth/me` and opens the dashboard.
5. Returning user signs in through `/login`; invalid credentials return an error without creating a session.

### Build and execute a test suite
1. From the dashboard, open **Test suites**.
2. Choose **New suite** and provide a name and description.
3. In the suite workspace, add a prompt and comma-separated expected keywords.
4. Add more cases as needed.
5. Select **Run suite**.
6. The backend creates a run, calls the deterministic mock provider for each prompt, evaluates keyword coverage, and stores the results.
7. The browser opens the execution report showing total, passed, failed, score, expected keywords, and generated response for every case.
8. Return to the suite, refine cases, and run again to create a new regression record.

### Logout and protected-route behavior
1. User selects **Log out** in the top navigation.
2. Frontend calls `POST /api/auth/logout`.
3. Backend deletes the server-side session and clears the HTTP-only cookie.
4. Frontend returns to `/login`.
5. Visiting `/dashboard` or another protected route without a valid session redirects to `/login`.

## Backend API routes

| Method | Endpoint | Authentication | Purpose |
|---|---|---|---|
| GET | `/api/health` | No | Health/provider status |
| POST | `/api/auth/register` | No | Create account and session |
| POST | `/api/auth/login` | No | Authenticate and create session |
| POST | `/api/auth/logout` | Session | Revoke session and clear cookie |
| GET | `/api/auth/me` | Session | Return current user |
| GET | `/api/dashboard` | Session | Account-scoped dashboard metrics |
| GET, POST | `/api/suites` | Session | List/create suites |
| GET, PUT, DELETE | `/api/suites/{id}` | Session | Read/update/delete owned suite |
| POST | `/api/suites/{id}/cases` | Session | Add a test case |
| DELETE | `/api/cases/{case_id}` | Session | Delete an owned case |
| POST | `/api/suites/{id}/run` | Session | Execute suite |
| GET | `/api/runs` | Session | List current user's runs |
| GET | `/api/runs/{id}` | Session | Run details and case results |
| GET | `/api/evaluations` | Session | Evaluation history |

## Architecture

```text
Browser (HTML / CSS / JavaScript)
        | same-origin fetch + HTTP-only session cookie
        v
FastAPI application and route handlers
        |-- Authentication/session service (PBKDF2 + opaque session token)
        |-- Suite and test-case services
        |-- Mock AI response provider
        |-- Keyword-overlap evaluator
        v
SQLAlchemy ORM -> SQLite database
```

## Tech stack

- Frontend: HTML5, CSS3, vanilla JavaScript, Fetch API, History API.
- Backend: Python 3.11+, FastAPI, Pydantic, SQLAlchemy.
- Database: SQLite.
- Authentication: PBKDF2 password hashing and HTTP-only cookie-backed server sessions.
- Testing: Pytest.

## Run locally on macOS

```bash
cd AstraTest-AI/backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install pytest
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`. Register a new account, create a suite, add test cases, and run it. API docs are available at `http://127.0.0.1:8000/docs`.

Run tests:

```bash
python -m pytest -q
```

## Project structure

```text
AstraTest-AI/
├── backend/
│   ├── app/
│   │   ├── auth.py
│   │   ├── db.py
│   │   ├── engine.py
│   │   ├── main.py
│   │   └── models.py
│   ├── frontend/
│   │   ├── index.html
│   │   ├── style.css
│   │   └── app.js
│   ├── tests/
│   └── requirements.txt
├── docs/
│   ├── architecture.svg
│   └── USER_FLOWS.md
└── README.md
```

## Security and production hardening notes

This is a local portfolio application. Before public production deployment, configure HTTPS and secure cookies, add CSRF protection/rate limiting/email verification/password reset, use migrations, add stronger audit logging, and move secrets/configuration to environment variables. The local cookie is configured for HTTP development. Do not reuse production passwords.

## Planned extensions

1. Add a provider interface for OpenAI-compatible APIs with environment-based secrets.
2. Add semantic evaluation metrics, configurable thresholds, and rubric-based scoring.
3. Add response latency/token/cost tracking and side-by-side model comparison.
4. Add test suite import/export, tags, and scheduled regression runs.
5. Add CI workflow and richer trend charts.
