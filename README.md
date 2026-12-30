# Student Assistant

Notes and groups for students. Python, SQLAlchemy (async), PostgreSQL and Alembic.

## Run

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env   # only if .env does not exist
docker compose up -d
.venv\Scripts\alembic.exe upgrade head
.venv\Scripts\python.exe main.py
```

راهنمای کامل و قدم‌به‌قدم فارسی: [GUIDE.md](GUIDE.md)
