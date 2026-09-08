# Student Status API

FastAPI backend for the Student Status institute operations platform. It uses SQLite persistence by default, seeds a complete demo institute on first start, and is structured for a later PostgreSQL migration.

## Run locally

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".\backend[dev]"
python -m uvicorn app.main:app --app-dir backend --reload
```

The first startup creates `backend/student_status.db` automatically and seeds demo students, payments, documents, and attendance. This file is local runtime state and is ignored by Git.

API documentation is available at `http://127.0.0.1:8000/docs`.

## Test

```powershell
python -m pytest backend/tests -q
```

## Endpoints

- `GET /api/health`
- `GET /api/dashboard/summary`
- `GET /api/students?search=sana&status=Due%20soon`
- `POST /api/students` (validated student profile and enrollment)
- `GET /api/students/export.csv`
- `GET /api/payments` (INR amounts in rupees)
- `POST /api/students/{student_id}/payments` (UPI, card, bank transfer, or cash)
- `GET /api/documents`
- `GET /api/me` (current student's safe profile and fee details)
- `GET /api/me/profile` (role-neutral profile summary for the current student)
- `GET /api/students/{student_id}/profile` (the same summary for an authorized student)
- `POST /api/auth/sso/{provider}/start`

### Profile summary shape

Profile consumers can process the same four sections for every student:

- `identity`: stable ID, student code, contact details, and location.
- `enrollment`: course, batch, start date, and current enrollment status.
- `finance`: fee totals, paid amount, balance, currency, and payment status.
- `activity`: attendance and document counts. `completion_percent` and attendance are `null` when that data has not been recorded.

The `profile_version` field allows clients to evolve independently when this contract changes.

## Production next step

Add tenant-aware authentication, PostgreSQL migrations, real OIDC/SAML callbacks, private object storage for uploaded files, and a payment provider webhook consumer before production deployment.
