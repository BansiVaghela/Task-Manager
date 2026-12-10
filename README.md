
# 🚀 Task Manager

A simple Task Management REST API built using **Python, FastAPI, PostgreSQL, and SQLAlchemy** as part of my DevOps learning journey.

## 🛠️ Tech Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Psycopg
- Pydantic
- Uvicorn

## ✨ Features

- Create tasks
- Retrieve all tasks
- Retrieve a task by ID
- Update tasks
- Delete tasks
- PostgreSQL database integration
- Interactive API documentation with Swagger UI

## 📁 Project Structure

```text
devops-task-manager/
├── main.py
├── database.py
├── models.py
├── schemas.py
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd devops-task-manager
```

### 2. Create and activate virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```env
DATABASE_URL=postgresql+psycopg://USERNAME:PASSWORD@localhost:5433/taskmanager
```

### 5. Run the application

```bash
uvicorn main:app --reload
```

## 📖 API Documentation

Once the application is running, access Swagger UI:

**http://127.0.0.1:8000/docs**

| Method | Endpoint | Description |
|:---:|---|---|
| POST | `/tasks` | Create a task |
| GET | `/tasks` | Get all tasks |
| GET | `/tasks/{task_id}` | Get task by ID |
| PUT | `/tasks/{task_id}` | Update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |

## 🗺️ Upcoming Improvements

- [ ] Dockerize the application
- [ ] Docker Compose
- [ ] CI/CD with GitHub Actions
- [ ] Automated testing
- [ ] Cloud deployment

---

**Learning by building, one step at a time.** 🚀
