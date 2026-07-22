# Autonomous Academic Deadline Manager - Detailed Q&A

This document answers core architecture and design questions for the current implementation.

---

## Core Concept

### 1) What makes this an "autonomous agent" rather than just a to-do list app?

A normal to-do app mostly stores tasks and waits for user action. This system actively:

- calculates task priority scores from urgency/importance/difficulty,
- generates a time-block schedule automatically,
- detects overload and suggests postponement,
- replans automatically after task or availability changes,
- explains decisions via LLM outputs (briefing and explanation endpoints).

So it does not only "record"; it observes, decides, acts, and updates.

### 2) What are the inputs and outputs of your system?

**Inputs**

- User profile data: available hours/day.
- Tasks: title, deadline, estimated_hours, priority_type, difficulty, status.
- Event changes: add/edit/delete/complete task, hours update.
- Optional simulation parameters.
- Optional natural-language task text for LLM parser.

**Outputs**

- Prioritized task list with computed score.
- Daily/weekly schedule blocks.
- Overload flags and postpone suggestions.
- LLM daily briefing and priority explanations.
- Analytics metrics (completed/missed, hours scheduled/completed).

### 3) Why did you choose to replan the entire schedule on every change instead of updating it incrementally?

For this project scope, full replanning gives stronger correctness and simpler logic:

- any change can affect all rankings (urgency changes continuously),
- incremental repair logic is complex and error-prone,
- full recompute keeps behavior deterministic and easy to reason about,
- scale is small enough (student-level task counts) that full replan is cheap.

---

## Priority Engine

### 4) Explain your priority formula. Why did you choose these specific weights?

Formula:

`score = (urgency * importance * difficulty_multiplier) / estimated_hours`

- `urgency = 1 / max(hours_remaining, 0.5)`
- `importance`: exam `3.0`, assignment `2.0`, general `1.0`
- `difficulty`: easy `1.0`, medium `1.2`, hard `1.5`
- divide by estimated hours to reward shorter high-impact tasks for near-term completion.

Weights are heuristic policy choices aligned to academic behavior:
- exams usually have highest consequences,
- assignments are next,
- general tasks are baseline.

### 5) Why is urgency calculated as `1 / hours_remaining` rather than just using raw hours?

Raw hours decrease as deadline approaches, which is inverse to "urgency".  
Using reciprocal gives higher values for nearer deadlines and naturally amplifies short windows:

- 2 hours remaining -> `0.5`
- 24 hours remaining -> `0.0417`

So closer deadlines rise sharply in priority.

### 6) What happens if two tasks have the exact same priority score? How does your heap handle ties?

Heap entries are pushed as `(-score, task_id, task)`:

- first key: negative score (max-heap behavior),
- second key: `task_id` tie-breaker.

So equal scores are resolved deterministically by `task_id` order.

### 7) Why is minimum `estimated_hours` set to 0.5? What breaks if it's 0?

If estimated hours were `0`, score division would fail (`division by zero`) and scheduling zero-length blocks becomes ambiguous.

The `0.5` minimum:
- prevents runtime math issues,
- enforces realistic minimum planning granularity,
- avoids "infinite priority" artifacts.

### 8) If a student has an exam in 2 hours that needs 5 hours of study, what score does it get and what does the system do?

Using current formula:

- urgency = `1/2 = 0.5`
- importance (exam) = `3.0`
- difficulty hard example = `1.5`
- estimated = `5`

`score = (0.5 * 3.0 * 1.5) / 5 = 0.45`

What system does:
- likely ranks it very high,
- schedules as much as possible immediately within available hours,
- if full completion before deadline is impossible, remaining blocks may end past deadline,
- overload logic highlights capacity shortfall.

### 9) Why is an exam weighted 3x more than a general task? Isn't that arbitrary?

It is a policy heuristic, not a mathematically proven universal constant.

Design intent:
- encode common academic priority expectations,
- keep behavior interpretable and easy to tune.

In production, this should be configurable or personalized (per user/course risk model).

---

## Scheduler

### 10) Walk me through exactly how a task gets split across two days.

Given remaining daily capacity:

1. pop highest-priority task,
2. if task hours <= remaining day hours, schedule full block,
3. else schedule partial block for remaining day hours,
4. carry leftover task hours to next day at study start hour,
5. continue until task remainder is zero.

Example: task 5h, day has 2h left:
- Day 1: 2h block,
- Day 2: 3h block.

### 11) What happens if a student has 10 hours of tasks but only 6 hours available — where does the overflow go?

Overflow is pushed into subsequent days.  
Scheduler does not discard hours; it keeps allocating forward day by day.  
If final blocks land after deadlines, those plans are effectively late-risk and overload logic indicates pressure.

### 12) Why does the study day start at 3 PM? Is that configurable?

Default is `15:00` (3 PM) from config.  
Yes, configurable through `STUDY_START_HOUR` in config/env.

### 13) What does "flagged" mean for a task whose last block falls after its deadline?

It means at least one planned block ends after the task deadline, indicating schedule infeasibility under current constraints.

In code, schedule payload includes `deadline_missed` metadata for block-level late detection.

### 14) Can two tasks overlap in the schedule? How do you prevent that?

No overlap by design in generated blocks:

- scheduler uses a single `day_cursor` timeline,
- each block starts at cursor and advances cursor forward,
- next block starts where previous ended.

So blocks are sequential within each day.

---

## Database

### 15) Why SQLite instead of PostgreSQL or MySQL?

For local demo/student project goals:

- zero setup,
- file-based portability,
- fast iteration.

For larger concurrent workloads, PostgreSQL is preferred.

### 16) What are the foreign key relationships in your schema?

- `tasks.user_id -> users.id`
- `schedule_blocks.user_id -> users.id`
- `schedule_blocks.task_id -> tasks.id`
- `analytics.user_id -> users.id`
- `daily_briefing_cache.user_id -> users.id`

### 17) Why store `priority_score` in DB if recalculated every time?

It is stored for display/debug visibility and quick UI rendering.  
Source of truth is recalculation during heap rebuild.

### 18) What is `is_simulation` on `schedule_blocks` used for?

It distinguishes simulation blocks from real schedule blocks.

Current behavior:
- persisted schedule uses `is_simulation=False`,
- simulation route computes in memory and returns simulated blocks without DB writes,
- field supports clear separation if persisted simulation were ever introduced.

### 19) How do you prevent one user from seeing another user's tasks?

All task/schedule/analytics queries filter by session user id:

- session carries `user_id`,
- protected routes enforce login,
- queries include `user_id=<session user>`.

So user scope is enforced server-side.

---

## Authentication

### 20) Why Flask sessions instead of JWT?

Sessions are simpler for same-origin web app behavior:

- less token plumbing,
- straightforward server validation,
- good fit for local/project scope.

JWT adds complexity (refresh, revocation strategy, token storage risks) not required here.

### 21) How does bcrypt work? Why not just hash with SHA-256?

`bcrypt` is adaptive password hashing with salt and configurable computational cost.  
SHA-256 alone is fast and vulnerable to brute-force/rainbow-table attacks.  
Password hashing should be slow and salted -> bcrypt is appropriate.

### 22) What happens if someone sends a request to `/api/tasks` without logging in?

`login_required` middleware returns:

- HTTP `401`
- JSON `{"error":"Unauthorized"}`

### 23) Where is the session data stored — client side or server side?

With Flask's default secure cookie session:

- cookie is stored client-side and signed by server secret,
- app trusts only signed untampered cookie contents.

For larger production systems, server-side session stores are common.

### 24) What is your `SECRET_KEY` used for and what happens if someone gets it?

`SECRET_KEY` signs session cookies (and other Flask cryptographic uses).  
If leaked, an attacker may forge session cookies and impersonate users.  
So it must stay secret and be rotated if exposed.

---

## LLM Integration

### 25) What happens if the Groq API is down? Does your app break?

No hard crash for core planner:

- parser endpoint returns fallback error ("AI parsing failed. Please fill manually."),
- briefing endpoint falls back to static motivational text,
- explanation endpoint falls back to raw score payload.

Core scheduling and task CRUD still work.

### 26) Why cache the daily briefing? What's downside of calling Groq on every dashboard load?

Caching reduces:

- latency,
- API cost,
- rate-limit pressure,
- repeated identical responses.

Calling every load is slower and wasteful.

### 27) When does the briefing cache invalidate and why?

Current behavior:

- cache keyed per user per day,
- invalidated on task mutations and available-hours update (implemented),
- ensures briefing reflects latest schedule/task state.

### 28) How does parser know defaults if user omits deadline?

Prompt explicitly instructs model defaults:

- deadline: coming Sunday 23:59,
- estimated_hours: 2.0,
- type: general,
- difficulty: medium.

So model is guided to produce complete structured output.

### 29) What model are you using and why Groq over OpenAI?

Configured model: `llama-3.1-70b-versatile` via Groq.

Why Groq for this project:
- fast responses,
- OpenAI-compatible API style,
- practical/free-tier friendliness for demo context.

---

## Simulation

### 30) How do you ensure simulation changes never touch database?

Simulation route:

- clones pending tasks into memory,
- runs scheduler on copied list,
- returns blocks directly,
- does not insert/update/delete DB schedule rows.

### 31) What is deep copy and why does it matter vs shallow copy?

- **Shallow copy** copies container, keeps references to same task objects.
- **Deep copy** duplicates nested objects too.

Why it matters:
- simulation mutations on shallow copy could leak into real task objects,
- deep copy isolates simulation safely.

### 32) If user runs simulation then closes browser, what happens?

Nothing persists.  
Simulation state is transient frontend state + backend in-memory response only.  
Closing browser discards it.

---

## Frontend

### 33) How does frontend know user is logged in?

`AuthContext` calls `/api/auth/me` on load.

- success -> user state set
- failure (401) -> user null, protected routes redirect to login.

### 34) What triggers schedule re-render after task add?

Task actions call API, then local state is refreshed (`load()` patterns).  
Updated state triggers React rerender automatically.

### 35) Why Recharts over Chart.js or D3?

Recharts is React-native and quick for dashboard-level charts with low boilerplate.

- D3 is more powerful but lower-level and more code-heavy.
- Chart.js is good but wrapper patterns can be less React-idiomatic for this scope.

### 36) What is Vite and why over CRA?

Vite is a modern frontend build/dev tool with:

- faster startup,
- fast HMR,
- leaner config and modern defaults.

CRA is older/slower for current workflows.

### 37) How does Axios handle session cookie?

Axios instance uses `withCredentials: true`, so browser sends session cookie with cross-origin requests (allowed by backend CORS credentials policy).

---

## General / Architecture

### 38) What would you change for 1000 students simultaneously?

Key upgrades:

- move SQLite -> PostgreSQL,
- run Flask behind production WSGI server (gunicorn/uvicorn workers),
- add Redis cache/session store,
- queue LLM calls async,
- add background scheduler jobs and observability,
- deploy with container orchestration and autoscaling.

### 39) What is CORS and why configure it?

CORS controls which frontend origins can call backend from browser.  
Since frontend and backend run on different ports (`517x` and `5000`), explicit CORS allowlist is required.

### 40) If more time, what feature add first?

Likely first: **personalized scheduling preferences** (preferred study windows, no-study days, focus blocks, course-level priorities), because it improves practical usability immediately.

### 41) Biggest limitation of current system?

Heuristic-only scheduling with no personalization/learning.  
It is deterministic and clear, but not yet adaptive to real completion behavior, energy patterns, or changing confidence.

### 42) How would you write a unit test for priority engine?

Example unit test plan:

1. create synthetic task objects with fixed deadlines/hours/type/difficulty,
2. freeze `now` timestamp,
3. call `calculate_priority_score`,
4. assert expected numeric output within tolerance,
5. test ordering with `build_priority_heap` and equal-score tie behavior via `task_id`.

This isolates scoring math from DB and API layers.

---

## Extra Note

Some current backend logs show deprecation warnings (`Query.get`, `datetime.utcnow`).  
They do not block functionality now, but should be modernized in a cleanup pass for long-term compatibility.
