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

