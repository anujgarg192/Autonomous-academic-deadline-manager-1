# Autonomous Academic Deadline & Priority Manager

A full-stack planner that helps students prioritize tasks, auto-generate study schedules, run what-if simulations, and track productivity.

## Tech Stack

- Backend: Flask, SQLAlchemy, SQLite, bcrypt, Groq SDK
- Frontend: React (Vite), Tailwind CSS, Axios, Recharts
- Auth: Flask session cookies

## Project Structure

- `backend/` Flask API and scheduling logic
- `frontend/` React app
- `requirements.txt` Python dependencies (root-level convenience)
- `backend/.env` local backend environment variables

## 1) Prerequisites

Install:

- Python 3.11+ (with `python` and `pip` in PATH)
- Node.js LTS (with `node` and `npm` in PATH)

## 2) Environment Setup

Create `backend/.env` (if not already present):

```env
SECRET_KEY=your-secret-key-change-this
DATABASE_URL=sqlite:///academic_manager.db
GROQ_API_KEY=your-groq-api-key-here
STUDY_START_HOUR=15
DEFAULT_AVAILABLE_HOURS=6.0
```

## 3) Install Dependencies

From project root:

```powershell
python -m pip install -r requirements.txt
```

Then frontend:

```powershell
cd frontend
npm install
```

## 4) Run the App (Two Terminals)

### Terminal A (Backend)

From project root:

```powershell
python backend/app.py
```

Backend URLs:

- `http://127.0.0.1:5000`
- Health check: `http://127.0.0.1:5000/api/health`

### Terminal B (Frontend)

```powershell
cd frontend
npm run dev
```

Frontend URL:

- Usually `http://localhost:5173`
- If busy, Vite may use another port (for example `http://localhost:5174`)

Use the exact URL printed in the terminal.

## 5) Quick Functional Check

1. Register a new account.
2. Add one task manually.
3. Confirm:
   - Dashboard shows pending task.
   - Schedule shows study blocks.
   - Briefing updates after task changes.
4. Mark task complete.
5. Open Schedule page and test simulation mode.
6. Open Analytics page and confirm charts load.

## 6) Common Issues & Fixes

### Unstyled frontend

Ensure `frontend/postcss.config.js` exists and restart Vite.

### Login/Register shows generic error

- Ensure backend is running.
- Ensure frontend and backend CORS ports match active frontend URL.

### Two frontend URLs (5173 and 5174) with different UI

You likely have two Vite servers running.

Fix:

1. Stop all frontend servers (`Ctrl + C` in each frontend terminal).
2. Start only one server (`npm run dev`).
3. Use only that single URL.

### LLM features not working

- Verify `GROQ_API_KEY` in `backend/.env`.
- Restart backend after editing `.env`.

## 7) Optional: Seed Test Data

```powershell
python backend/seed.py
```

Creates:

- user: `testuser`
- password: `test123`

## Notes

- SQLite DB is local file-based (`academic_manager.db`).
- This is a development setup, not production deployment.
