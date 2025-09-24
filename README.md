# Async Fintech Wallet System

Async FastAPI service with async SQLAlchemy (PostgreSQL), Pydantic v2, Celery + Redis, Docker, Alembic, and Pytest.

## Features
- Async FastAPI with routers for users, wallets, transactions
- async SQLAlchemy 2.0 models and sessions (PostgreSQL + asyncpg)
- Pydantic v2 schemas
- Celery + Redis background task for processing transactions
- Alembic migrations
- Dockerfile and docker-compose for backend, Postgres, Redis, Celery worker
- Tests with pytest + httpx
- Black, Flake8, Mypy

## Project Structure
```
app/
  api/
    users.py
    wallets.py
    transactions.py
    deps.py
  core/
    config.py
  db/
    session.py
  models/
    user.py
    wallet.py
    transaction.py
  schemas/
    user.py
    wallet.py
    transaction.py
  services/
    user_service.py
    wallet_service.py
    transaction_service.py
  celery_app.py
alembic/
  env.py
  versions/
    0001_init.py
Dockerfile
docker-compose.yml
requirements.txt
pyproject.toml
```

## Local Development
1. Create virtualenv and install deps:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Start Postgres and Redis via Docker Compose:
```bash
docker compose up -d db redis
```

3. Run Alembic migrations:
```bash
alembic upgrade head
```

4. Run the app:
```bash
uvicorn app.main:app --reload
```

5. Run Celery worker:
```bash
celery -A app.celery_app.celery_app worker --loglevel=INFO
```

## Docker
- Build image:
```bash
docker build -t async-wallet:latest .
```
- Run full stack with hot-reload for backend, Postgres, Redis, worker:
```bash
docker compose up --build
```
- Stop:
```bash
docker compose down
```

API available at `http://localhost:8000`, docs at `http://localhost:8000/docs`.

## API Overview
- Users
  - POST `/api/v1/users/` { email, full_name }
  - GET `/api/v1/users/{id}`
  - GET `/api/v1/users/`
  - PATCH `/api/v1/users/{id}` { full_name? }
  - DELETE `/api/v1/users/{id}`
- Wallets
  - POST `/api/v1/wallets/` { owner_id, currency }
  - GET `/api/v1/wallets/{id}`
  - GET `/api/v1/wallets/`
  - PATCH `/api/v1/wallets/{id}` { currency? }
  - DELETE `/api/v1/wallets/{id}`
- Transactions
  - POST `/api/v1/transactions/` { from_wallet_id?, to_wallet_id?, amount }
  - GET `/api/v1/transactions/{id}`
  - GET `/api/v1/transactions/`
  - POST `/api/v1/transactions/{id}/process`

Notes:
- Deposit: set `to_wallet_id` only. Withdraw: set `from_wallet_id` only. Transfer: set both.
- Processing validates balances and currency; updates balances atomically.

## Testing
```bash
pytest -q
```

## Type-Checking & Linting
```bash
mypy app
flake8
black --check .
```

## Environment Variables
See `app/core/config.py` for defaults. Override via `.env` or environment.
