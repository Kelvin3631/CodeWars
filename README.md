# CODE WARS — Master the Code. Conquer the Challenge.

Interactive multi-language programming learning platform: structured lessons, an in-browser Monaco editor,
sandboxed code execution, test-case–graded exercises, and sequential progression.

**Status: Phases 1–4 of the spec are implemented** (foundation, learning management, coding environment,
assessments). Phase 5 (certificates, PDF, QR verification), Phase 6 (admin dashboard and admin CRUD API) and
the Phase 7 frontend tests / production hardening are **not built yet**. See [Status](#status).

## Architecture

| Part | Tech | Notes |
|---|---|---|
| `frontend/` | React 18, Vite, Tailwind, Monaco, Axios, React Router | Dark/light theme, responsive sidebar layout |
| `backend/` | FastAPI, SQLAlchemy 2, Pydantic 2, PyJWT, bcrypt | Modular routers/services as in the spec |
| MySQL 8 | via PyMySQL | SQLite is used only for tests / quick local dev |
| Execution | Local subprocess runner (default) or **Judge0 CE** (optional) | Student code never runs inside the API process |

### Code execution security
Code runs in a child process (`app/services/local_runner.py`), never inside the API process. See "Code execution" below for limits and caveats. Hidden test data is never returned to the client.

### Progression rules (enforced on the backend)
- Each language has Beginner → Intermediate → Advanced courses; a level unlocks when the previous is complete.
- Within a course a lesson unlocks when all earlier *required* lessons are complete.
- A lesson completes only when its mandatory exercises have a passing submission. Opening a page never completes anything.
- Progress % = (completed required lessons + passed mandatory exercises) / (required lessons + mandatory exercises).
- Hidden test cases are executed server-side; their inputs, expected outputs and your output are never returned.

## Running it (no Docker)

You need: **Python 3.11+**, **Node 18+**, and (only for running exercises in a given language) that language's
toolchain: `python`, `node`, `java`+`javac`, `g++`, `php`, `mono`/`mcs` for C#.

### 1. Backend (terminal 1)
```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
# edit .env: set JWT_SECRET (python -c "import secrets; print(secrets.token_urlsafe(64))")
python -m app.seed                 # creates tables + loads the curriculum (run once)
uvicorn app.main:app --reload
```
API docs: http://localhost:8000/api/docs

### 2. Frontend (terminal 2)
```bash
cd frontend
cp .env.example .env               # Windows: copy .env.example .env
npm install
npm run dev
```
Open http://localhost:5173

### AI Code Tutor (optional)

After a student submits an exercise, Code Wars requests an explanation from an OpenAI-compatible Chat Completions API and displays it beneath the assessment result. The tutor explains the submitted approach and relevant concepts; for an unsuccessful attempt it gives a debugging hint instead of a complete replacement solution. Grading remains entirely server-side and still works if AI is disabled or unavailable.

To enable it, edit `backend/.env` and set:

```env
AI_API_KEY=your_provider_api_key
AI_BASE_URL=https://api.openai.com/v1
AI_MODEL=gpt-4o-mini
AI_TIMEOUT_SECONDS=25
```

Use the base URL and model name supplied by your chosen OpenAI-compatible provider if you use a different service. Restart the backend after changing these values. **Never put the AI API key in the frontend or commit it to source control.** The tutor endpoint checks submission ownership, is rate-limited, and does not send hidden test-case data to the AI provider.

## Database
Default is SQLite (`DATABASE_URL=sqlite:///./dev.db`), nothing to install. To use MySQL on your machine instead,
create the database (`CREATE DATABASE codewars;`) and set `DATABASE_URL=mysql+pymysql://root:PASSWORD@localhost:3306/codewars`
in `backend/.env`, then run `python -m app.seed` again.

### Code execution
Code runs on the **server** (the machine running uvicorn), never on students' computers, so students install nothing.
`EXECUTOR=auto` (default) picks a runner per language:
1. **Local**: used if that language's toolchain is installed on the server (`python`, `node`, `java`+`javac`, `g++`, `php`, `mono`/`mcs`). Limits: timeout, CPU/file/process limits (Linux/macOS), stripped environment. **Not a real sandbox**, so use it for local/trusted use only.
2. **Remote Judge0**: used when the local toolchain is missing and `JUDGE0_URL` is set (your own instance, or Judge0 CE on RapidAPI via `JUDGE0_RAPIDAPI_KEY`). No compilers needed on the server.
3. **Unavailable**: if neither works, the language shows "Runner offline" and Run/Submit are disabled with a clear message. Nothing is graded incorrectly.

`GET /api/runtimes` shows what is available right now.

## Environment variables

| Variable | Where | Purpose |
|---|---|---|
| `DATABASE_URL` | backend | SQLAlchemy URL, e.g. `mysql+pymysql://user:pass@host:3306/codewars` |
| `JWT_SECRET` | backend | Required; app refuses to start with an empty or `CHANGE_ME` value |
| `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES` | backend | Token settings (HS256, 60) |
| `CORS_ORIGINS` | backend | Comma-separated allowed frontend origins |
| `EXECUTOR` | backend | `auto` (default), `local` or `judge0` |
| `JUDGE0_URL`, `JUDGE0_AUTH_TOKEN`, `JUDGE0_RAPIDAPI_KEY`, `JUDGE0_RAPIDAPI_HOST` | backend | Optional remote runner (see Code execution) |
| `PUBLIC_BASE_URL`, `CERT_STORAGE_DIR` | backend | Reserved for certificates (Phase 5) |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | backend | Optional: seed creates one admin if both are set |
| `AI_API_KEY`, `AI_BASE_URL`, `AI_MODEL`, `AI_TIMEOUT_SECONDS` | backend | Optional AI Tutor using an OpenAI-compatible Chat Completions API; key stays server-side |
| `APP_ENV` | backend | `development` auto-creates tables; anything else expects migrations |
| `VITE_API_URL` | frontend (`frontend/.env`) | Backend base URL, e.g. `https://api.example.com/api` |

Never commit `.env` or real credentials (git-ignored).

## Database migrations
Models live in `backend/app/models`. For production use Alembic (already in `requirements.txt`):
```bash
cd backend
alembic init migrations          # first time only; point env.py at app.database.Base and DATABASE_URL
alembic revision --autogenerate -m "initial schema"
alembic upgrade head
```
An initial Alembic revision is not generated yet (see Status). In `APP_ENV=development` tables are created automatically.

## Production build
- Frontend: `cd frontend && npm run build` produces static files in `dist/` to serve from any static host.
- Backend: `uvicorn app.main:app --host 0.0.0.0 --port 8000` behind HTTPS; set `CORS_ORIGINS` to your real frontend origin, use `EXECUTOR=judge0` if untrusted users will run code.
- The built-in rate limiter is per-process memory; use a shared limiter when running several workers. The AI Tutor is optional: set `AI_API_KEY` in `backend/.env`; grading still works if AI is not configured or temporarily unavailable. Hidden test data is not sent to the AI provider.

## API (implemented)
Interactive docs at `/api/docs`.

| Area | Endpoints |
|---|---|
| Auth | `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/logout-all` |
| Users | `PATCH /api/users/me`, `POST /api/users/me/password`, `GET /api/users/me/history` |
| Languages | `GET /api/languages`, `GET /api/languages/{id}` |
| Courses | `GET /api/courses`, `GET /api/courses/{id}` |
| Lessons | `GET /api/lessons/{id}`, `POST /api/lessons/{id}/complete` |
| Exercises | `GET /api/exercises/{id}`, `POST …/run`, `POST …/submit`, `POST …/ai-feedback`, `GET …/submissions`, `GET /api/exercises/submissions/{id}/code` |
| Progress | `GET /api/progress`, `GET /api/progress/{course_id}` |

## Testing
```bash
cd backend && pytest -q
```
- `tests/test_evaluation.py` — scoring, partial credit, compile/runtime/timeout statuses, hidden-case leak checks (pure logic, fake runner).
- `tests/test_api.py` — registration/login, duplicates, invalid credentials, unauthorized access, suspended users, token invalidation, lesson locking, progression, hidden-test protection, submission ownership, execution-service outage. The execution call is faked, so no language toolchains are needed.
- Not automated yet: sandbox security tests against a live Judge0 (infinite loop, memory bomb, network access, file access), frontend tests, responsive checks.

## Curriculum content
The seed creates 6 languages × 3 levels × 9 topics = 162 lessons, each with a graded exercise drawn from a shared
28-problem bank (expected outputs are generated from reference solutions). Starter code is per language. Full
worked examples (syntax, code, expected output, explanation) are authored for four beginner topics per language;
other lessons have the explanation, objectives and exercise only. Expand content through the admin tools once Phase 6 exists.

## Status

| Phase | State |
|---|---|
| 1 Foundation (setup, MySQL, auth, dashboard) | Built |
| 2 Learning management (curriculum, navigation, progress) | Built (admin editing of content not yet) |
| 3 Coding environment (Monaco, Judge0 service, console, errors) | Built |
| 4 Assessments (test cases, scoring, history, progression) | Built |
| 5 Certificates (eligibility, PDF, QR, verification page) | **Not built** — eligibility logic exists in `services/progress_tracking.py` |
| 6 Admin dashboard + admin API | **Not built** — `require_admin` dependency exists |
| 7 Tests/deploy | Backend tests written; deploy files written; Alembic revision not generated |

**Verification honesty:** this code was written in an environment without network access, so FastAPI,
SQLAlchemy, MySQL, Judge0 and npm packages could not be installed. What has been run: Python compile checks,
the scoring/evaluation tests, seed-data integrity checks, and a JSX syntax check. What has **not** been run:
`tests/test_api.py`, the FastAPI app, MySQL, a real Judge0 execution, and the frontend build. Expect to fix
small integration issues on first run.
