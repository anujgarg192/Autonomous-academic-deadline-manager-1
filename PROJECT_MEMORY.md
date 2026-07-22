# Project Memory - Autonomous Academic Deadline Manager

This file is a persistent memory snapshot of the project so future chat sessions can quickly recover context.

## Quick Identity

- Project: `Autonomous Academic Deadline & Priority Manager`
- Goal: Student planner that prioritizes tasks, auto-generates schedules, supports what-if simulation, and shows analytics.
- Stack:
  - Backend: Flask, Flask-CORS, Flask-SQLAlchemy, SQLite, bcrypt, Groq SDK
  - Frontend: React + Vite, Tailwind CSS, Axios, Recharts
  - Auth: Flask session cookies (`withCredentials: true` on frontend)

## Run/Restart Commands

From repo root:

- Backend:
  - `python backend/app.py`
- Frontend:
  - `cd frontend`
  - `npm run dev`

Health endpoint:

- `GET /api/health` -> `{"status":"ok"}`

## Repository Map (Important Files)

- `README.md`: setup/run/troubleshooting guide.
- `SYSTEM_QA_DETAILED.md`: architecture and interview-style explanations.
- `backend/app.py`: app factory, CORS, route registration, schedule + LLM endpoints.
- `backend/models.py`: SQLAlchemy models.
- `backend/database.py`: DB init and `create_all`.
- `backend/auth/routes.py`: register/login/logout/me/hours + `login_required`.
- `backend/tasks/routes.py`: task CRUD + parse + complete.
- `backend/analytics/routes.py`: last-7-days analytics API.
- `backend/scheduler/priority_engine.py`: priority formula + heap builder.
- `backend/scheduler/scheduler.py`: full replanning pipeline + simulation + overload logic.
- `backend/llm/groq_client.py`: Groq calls for parse/explain/briefing.
- `backend/seed.py`: seeds demo user + tasks.
- `backend/smoke_test.py`: endpoint smoke test script.
- `frontend/src/App.jsx`: routing + protected pages.
- `frontend/src/context/AuthContext.jsx`: session bootstrap and auth actions.
- `frontend/src/pages/*`: Dashboard, Tasks, Schedule, Analytics, Login.
- `frontend/src/components/*`: task modal/cards, schedule blocks, banners, navbar.
- `frontend/src/api/axios.js`: API base URL and credentials.

## Data Model (Backend)

Defined in `backend/models.py`:

- `User`
  - `id`, `username`, `password_hash`, `available_hours`
- `Task`
  - `id`, `user_id`, `title`, `deadline`, `estimated_hours`, `priority_type`, `difficulty`, `status`, `priority_score`
- `ScheduleBlock`
  - `id`, `user_id`, `task_id`, `scheduled_date`, `start_time`, `end_time`, `is_simulation`
- `Analytics`
  - `id`, `user_id`, `date`, `tasks_completed`, `tasks_missed`, `hours_scheduled`, `hours_completed`
- `DailyBriefingCache`
  - `id`, `user_id`, `date`, `briefing_text`

## Priority and Scheduling Logic

Priority score (`backend/scheduler/priority_engine.py`):

- `score = (urgency * importance * difficulty) / estimated_hours`
- `urgency = 1 / max(hours_remaining, 0.5)`
- importance map:
  - exam: `3.0`
  - assignment: `2.0`
  - general: `1.0`
- difficulty map:
  - easy: `1.0`
  - medium: `1.2`
  - hard: `1.5`
- heap tuple: `(-score, task_id, task)` for deterministic tie-breaking.

Scheduler (`backend/scheduler/scheduler.py`):

- Replans fully on key mutations.
- Uses daily capacity `user.available_hours`.
- Splits tasks into sequential blocks from `study_start_hour` (default 15:00).
- Persists non-simulation schedule to DB.
- Computes overload and postpone suggestions.
- Marks overdue pending tasks as `missed`.

## API Surface (Current)

Auth:

- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/logout`
- `GET /api/auth/me`
- `PATCH /api/auth/hours`

Tasks:

- `GET /api/tasks`
- `POST /api/tasks`
- `POST /api/tasks/parse`
- `PUT /api/tasks/<task_id>`
- `DELETE /api/tasks/<task_id>`
- `PATCH /api/tasks/<task_id>/complete`

Schedule:

- `GET /api/schedule/today`
- `GET /api/schedule/week`
- `POST /api/schedule/simulate`

LLM:

- `GET /api/llm/briefing`
- `GET /api/llm/explain/<task_id>`

Analytics:

- `GET /api/analytics`

## Frontend Behavior Summary

- Login page supports register/login in one form.
- Protected routes gate dashboard/tasks/schedule/analytics.
- Dashboard:
  - Calls `/api/schedule/today` and `/api/llm/briefing`.
  - Shows overload banner, briefing text, pending tasks, today blocks.
- Tasks page:
  - Lists tasks sorted by score.
  - Modal supports manual input and AI parsing (`/api/tasks/parse`).
- Schedule page:
  - Weekly grouped cards.
  - Simulation modes: `add_task`, `skip_day`, `reduce_hours`.
- Analytics page:
  - Last 7 days, productivity stats + charts.

## Environment and Config

Backend config in `backend/config.py`:

- `SECRET_KEY`
- `DATABASE_URL` (default sqlite)
- `GROQ_API_KEY`
- `STUDY_START_HOUR`
- `DEFAULT_AVAILABLE_HOURS`

## Known Risks / Cleanup Targets

- `backend/.env.example` currently contains a real-looking Groq key value.
  - Action: rotate key and replace with placeholder immediately.
- SQLAlchemy legacy access patterns:
  - `User.query.get(...)` appears in multiple routes and can be modernized.
- `datetime.utcnow()` is used broadly; can be modernized for clearer timezone handling.
- Limited automated tests beyond `smoke_test.py`.

## Recommended First Improvements (When Resuming Work)

1. Security hygiene:
   - Remove any real secret from tracked files (`.env.example`) and rotate compromised keys.
2. Compatibility cleanup:
   - Replace deprecated ORM access and modernize datetime usage.
3. Testing:
   - Add unit tests for priority engine and scheduler edge cases.
   - Add API tests for auth/task/schedule flows.
4. Robust validation:
   - Harden simulation payload/date parsing and return friendly 4xx errors.

## How to Use This Memory in Future Chats

Start a new session with:

- "Please read `PROJECT_MEMORY.md` first, then continue."

This gives future assistants a fast context bootstrapping point after restart.
