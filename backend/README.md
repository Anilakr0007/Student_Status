# Student Status API

FastAPI backend for the Student Status institute operations platform. The current slice uses seeded in-memory data so the API can be exercised before PostgreSQL is connected.

## Run locally

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".\backend[dev]"
python -m uvicorn app.main:app --app-dir backend --reload
```

API documentation is available at `http://127.0.0.1:8000/docs`.

## Test

```powershell
python -m pytest backend/tests -q
```

## Endpoints

- `GET /api/health`
- `GET /api/dashboard/summary`
- `GET /api/students?search=sana&status=Due%20soon`
- `GET /api/students/export.csv`
- `GET /api/payments` (INR amounts in rupees)
- `GET /api/documents`
- `GET /api/me` (current student's safe profile and fee details)
- `POST /api/auth/sso/{provider}/start`

## Production next step

Replace the seeded tuple in `app/main.py` with a repository layer backed by PostgreSQL, then add tenant-aware authentication, SQLAlchemy/SQLModel persistence, real OIDC/SAML callbacks, and a payment provider webhook consumer.
