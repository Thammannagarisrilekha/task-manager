# Task Management API

A single-user REST API built with **Python, FastAPI, SQLite, and SQLAlchemy**. It supports task creation, retrieval, updates, deletion, filtering, sorting, and a simple forward-only status workflow.

## Features

- Create, read, update, and delete tasks.
- Task fields: `title`, `description`, `status`, `priority`, and `due_date`.
- Filter tasks by status: `pending`, `in_progress`, or `done`.
- Sort tasks by `due_date`, `created_at`, `title`, or `priority`. Prefix a sort value with `-` for descending order.
- Status workflow: `pending -> in_progress -> done`. Moving a task backwards is rejected.
- SQLite database with SQLAlchemy ORM.
- Interactive Swagger documentation at `/docs`.
- No authentication or user accounts, as specified in the project guide.

## Project structure

```text
task-manager-api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   └── crud.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Requirements

- Python 3.10 or newer
- pip

## Run locally

Run these commands from the `task-manager-api` directory.

### 1. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Start the API

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

Open **http://127.0.0.1:8000/docs** to try all endpoints in Swagger UI. The SQLite database file (`tasks.db`) is created automatically on first startup in the project directory.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/tasks` | Create a task |
| GET | `/tasks` | List tasks; supports `status` and `sort` query parameters |
| GET | `/tasks/{id}` | Get one task |
| PUT | `/tasks/{id}` | Update a task |
| DELETE | `/tasks/{id}` | Delete a task |

### Example: create a task

`POST /tasks`

```json
{
  "title": "Complete cloud computing assignment",
  "description": "Finish the API project documentation",
  "status": "pending",
  "priority": "high",
  "due_date": "2026-12-15"
}
```

### Example: filter and sort

```text
GET /tasks?status=pending&sort=due_date
GET /tasks?status=in_progress&sort=-created_at
GET /tasks?sort=title
```

### Example: move a task through the workflow

Use `PUT /tasks/{id}` with:

```json
{
  "status": "in_progress"
}
```

Then update it to `"done"`. A request to move it back to an earlier status returns HTTP `422`.

## Common responses

- `201 Created` — task created.
- `200 OK` — task or task list returned / task updated.
- `204 No Content` — task deleted.
- `404 Not Found` — task ID does not exist.
- `422 Unprocessable Entity` — invalid request data or invalid backwards status transition.

## Push to GitHub

Create an empty repository on GitHub (without adding a README or license), then run these commands from the project directory:

```bash
git init
git add .
git commit -m "Initial commit: task management API"
git branch -M main
git remote add origin <your-repo-url>
git push -u origin main
```

Replace `<your-repo-url>` with the URL of your GitHub repository.

## Scope

This version implements all core features and required endpoints in the supplied project guide. Optional stretch features (categories/tags, scheduled due-date reminders, and pagination) are not included.
