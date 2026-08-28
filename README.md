# Student Status

Student Status is an institute operations dashboard for managing student profiles, course enrollment, attendance, payments, learning progress, documents, and completion.

## Current MVP

The first runnable slice is a browser app and installable PWA. Open [index.html](index.html) directly in a browser to explore the dashboard, student directory, courses, payments, documents, attendance, reports, settings, search, responsive navigation, and SSO sign-in flow. For offline caching and live API data, serve the repository over HTTP instead of opening the file directly.

The product and technical plan is documented in [STUDENT_PLATFORM_SPEC.md](STUDENT_PLATFORM_SPEC.md).

## Run The API

See [backend/README.md](backend/README.md) for the FastAPI setup. Start it with `python -m uvicorn app.main:app --app-dir backend --reload`, then serve the repository root with any static web server. The frontend falls back to seed data when the API is unavailable.

## Backend Status

The Python backend is now a persistent FastAPI application with SQLite storage, Pydantic validation, Polars reporting/filtering, student creation, INR payment recording, documents, attendance seed data, CSV export, and a student-safe `/api/me` endpoint. See [backend/README.md](backend/README.md) for setup and API details.

For production, replace SQLite with PostgreSQL migrations, connect real OIDC/SAML callbacks, add server-side session authentication, private object storage, and payment-provider webhooks.
