# Student Status Platform

A multi-tenant student operations platform for training institutes and education businesses. It gives staff one operational view of student profiles, enrollments, payments, attendance, progress, certificates, and required documents while giving students a simple self-service portal.

## Product Direction

Position the product as a polished B2B SaaS platform for modern training institutes:

- Clean, fast dashboard for administrators and counselors.
- Responsive student portal for web and mobile-sized screens.
- Role-based access with tenant isolation for each institute.
- Action-oriented workflows: identify overdue payments, missing documents, inactive learners, and upcoming course milestones.
- Auditability for every sensitive change.

## Primary Users

- **Platform owner:** manages institutes, plans, feature flags, and support access.
- **Institute admin:** manages the institute, users, courses, batches, fees, and reports.
- **Counselor/admissions staff:** creates leads and students, manages applications and enrollment.
- **Finance staff:** issues invoices, records payments, manages refunds, and follows up on overdue balances.
- **Trainer:** manages attendance, assessments, learning progress, and feedback for assigned batches.
- **Student:** views profile, schedule, progress, payments, receipts, and documents.
- **Parent/sponsor (optional):** read-only access to a linked student's attendance and payment status.

## Core Modules

### 1. Authentication and Access

- Email/password login with email verification and password reset.
- SSO using OpenID Connect and SAML 2.0 for institute-managed identity providers.
- Support Google and Microsoft sign-in for smaller institutes.
- MFA using authenticator app or email OTP for staff accounts.
- Tenant-aware RBAC and optional branch-level access restrictions.
- Session management, device list, sign-out-all, rate limiting, and login audit history.
- Invite-based staff onboarding and deactivation without deleting historical records.

Suggested roles and permissions:

| Role | Scope |
|---|---|
| Platform owner | All tenants and platform configuration |
| Institute admin | Full access within an institute |
| Counselor | Leads, applications, students, and enrollment |
| Finance | Billing, invoices, payments, and finance reports |
| Trainer | Assigned courses, batches, attendance, and assessments |
| Student | Own profile, enrollment, documents, payments, and progress |
| Parent/sponsor | Explicitly shared read-only data |

### 2. Student 360 Profile

- Unique student ID and searchable profile.
- Personal details, contact information, emergency contact, address, and profile photo.
- Guardian/parent/sponsor relationships.
- Education, experience, skills, goals, and source of admission.
- Enrollment history, attendance summary, progress, certificates, invoices, and documents.
- Status lifecycle: lead, applicant, active, paused, completed, withdrawn, alumni.
- Duplicate detection by email, phone, and configurable identity fields.
- Timeline of important events and staff notes with visibility controls.

### 3. Admissions and Enrollment

- Lead capture, application form, review checklist, and conversion to student.
- Course, branch, batch, start date, delivery mode, and counselor assignment.
- Enrollment state machine: pending, confirmed, active, completed, cancelled.
- Waitlist and transfer between batches with a recorded reason.
- Enrollment agreement and consent capture.
- Bulk import from CSV with validation preview and error download.

### 4. Courses, Batches, and Scheduling

- Course catalog with description, skills, duration, prerequisites, price, and status.
- Versioned course structure: modules, lessons, assignments, and assessments.
- Batch capacity, trainer assignment, timetable, room/meeting link, and holidays.
- Calendar views for staff and students.
- Optional integrations for Google Calendar, Microsoft 365, and Zoom/Teams.
- Conflict detection for trainer, room, and student schedules.

### 5. Attendance and Learning Progress

- Session attendance: present, absent, late, excused, or not recorded.
- Trainer-friendly bulk marking and correction workflow.
- Attendance thresholds with alerts to student, counselor, and optionally sponsor.
- Module completion, assessment scores, assignment status, trainer feedback, and learning milestones.
- Student progress dashboard with completion percentage and next actions.
- Certificate eligibility rules based on attendance, payment, and completion requirements.

### 6. Payments and Finance

- Fee plans attached to an enrollment, including discounts, taxes, scholarships, and sponsorships.
- Invoices with due dates, installment schedules, balance, and status.
- Payment recording for cash, bank transfer, card, and online payment gateway.
- Online checkout through a pluggable provider such as Stripe or Razorpay.
- Webhook-based payment confirmation with idempotency protection.
- Receipts, refunds, failed payments, partial payments, and credit notes.
- Automated reminders before and after due dates through email, SMS, or WhatsApp provider.
- Finance dashboard: collected, outstanding, overdue, refunds, and revenue by course or batch.
- Never store raw card numbers or CVV; use payment-provider tokens and hosted checkout.

Payment statuses: `draft`, `issued`, `partially_paid`, `paid`, `overdue`, `cancelled`, `refunded`.

### 7. Documents and Compliance

- Configurable document types: identity proof, photo, certificates, agreement, invoice receipt, and transfer document.
- Required/optional rules per course, branch, or enrollment stage.
- Secure upload with file type and size validation, malware scanning, and private storage.
- Document states: missing, uploaded, under_review, approved, rejected, expired.
- Staff review with rejection reason and student resubmission flow.
- Expiration dates and automatic reminders.
- Signed URLs for downloads; documents must never be publicly accessible.
- Retention and deletion policy configurable by institute.

### 8. Communication and Notifications

- In-app notification center with unread count.
- Email templates for welcome, enrollment, invoices, overdue fees, missing documents, attendance, and completion.
- Notification preferences per user and channel.
- Bulk but permission-controlled announcements by course, batch, or status.
- Delivery log, retry handling, and bounce/failure visibility.

### 9. Reports and Administration

- Filters and exports for students, enrollment, attendance, payments, documents, and completion.
- Dashboard widgets configurable by role.
- Scheduled reports delivered to authorized staff.
- Institute settings: branding, branches, timezone, currency, tax rules, grading, and academic calendar.
- Custom fields and configurable status/checklist rules.
- Import/export job history and data correction tools.
- Full audit log with actor, timestamp, entity, action, before/after values, and IP/device metadata.

## Recommended Frontend Architecture

- **Framework:** Next.js with TypeScript and App Router.
- **UI:** Tailwind CSS plus an accessible component system such as shadcn/ui.
- **Data:** TanStack Query for server state; React Hook Form and Zod for forms and validation.
- **Tables:** TanStack Table with server-side filtering, sorting, pagination, and column visibility.
- **Charts:** Recharts or Apache ECharts for finance and progress analytics.
- **State and UX:** URL-driven filters, optimistic updates only for safe actions, skeleton loading, empty states, error recovery, keyboard navigation, and responsive layouts.
- **Visual direction:** professional training-operations SaaS; strong typographic hierarchy, restrained color accents, dense but readable tables, clear status badges, and mobile-friendly action drawers.
- **Accessibility:** WCAG 2.2 AA target, visible focus states, semantic landmarks, keyboard-complete workflows, and accessible chart summaries.

Suggested routes:

```text
/login                         Authentication and SSO entry
/dashboard                     Role-specific overview
/students                      Student directory
/students/:id                  Student 360 profile
/admissions                    Leads and applications
/courses                       Course catalog and curriculum
/batches                       Batch, schedule, and roster management
/attendance                    Attendance operations
/progress                      Learning progress and assessments
/finance/invoices              Invoices and payment plans
/finance/payments              Payment transactions and refunds
/documents                     Review queue and document policies
/reports                       Analytics and exports
/settings                      Institute, users, roles, integrations, branding
```

## Recommended Backend Architecture

- **API:** FastAPI with Python 3.12+, typed Pydantic v2 schemas, REST/OpenAPI contracts, and webhooks.
- **Analytics and data work:** Polars for fast in-process filtering, aggregation, reporting, and CSV exports.
- **Database:** PostgreSQL with SQLAlchemy 2.x or SQLModel and Alembic migrations.
- **Cache/jobs:** Redis with arq or Celery for reminders, imports, exports, document processing, and webhook retries.
- **Storage:** S3-compatible private object storage with server-issued signed URLs.
- **Search:** PostgreSQL full-text search initially; OpenSearch only when scale requires it.
- **Identity:** Auth.js or a dedicated identity provider such as Keycloak, Auth0, Clerk, or Azure AD B2C. Keep SSO provider configuration per tenant.
- **Observability:** structured logs, request IDs, OpenTelemetry traces, metrics, and error monitoring.
- **Deployment:** Dockerized services, managed PostgreSQL/Redis/object storage, CI checks, preview environments, and separate staging/production configuration.

Backend boundaries:

```text
identity       users, sessions, MFA, SSO, roles, permissions
tenants        institutes, branches, settings, branding
students       profiles, relationships, notes, lifecycle
admissions     leads, applications, enrollment
academics      courses, curriculum, batches, schedules
attendance     sessions, records, thresholds
progress       milestones, assessments, feedback, certificates
billing        fee plans, invoices, payments, refunds, webhooks
documents      requirements, files, reviews, retention
notifications  templates, preferences, deliveries, retries
reporting      filters, exports, scheduled reports
audit          immutable activity records
```

## Data and Security Rules

- Every tenant-owned table includes `tenant_id`; enforce tenant filtering in the service layer and database policies where practical.
- Use UUIDs or equivalent non-sequential public identifiers.
- Validate all input at the API boundary and authorize every object access server-side.
- Encrypt data in transit and at rest; protect secrets with a managed secret store.
- Log security events without logging passwords, tokens, payment secrets, or document contents.
- Apply least privilege to staff roles and require re-authentication for exports, refunds, and identity changes.
- Define backup, restore testing, retention, breach response, and data export/deletion procedures.
- Account for applicable privacy laws and institute policy, including consent, access, correction, and deletion requests.

## Initial API Surface

```text
POST   /auth/login
POST   /auth/sso/:provider/start
GET    /auth/sso/:provider/callback
GET    /me
GET    /students?status=&courseId=&search=
POST   /students
GET    /students/:studentId
PATCH  /students/:studentId
POST   /enrollments
GET    /courses
GET    /batches/:batchId/roster
POST   /attendance/sessions/:sessionId/records
GET    /students/:studentId/progress
POST   /invoices
POST   /payments/checkout
POST   /webhooks/payments/:provider
POST   /documents/upload-url
POST   /documents/:documentId/review
GET    /reports/finance
GET    /audit-logs
```

All mutating endpoints should return a request ID, use consistent error objects, and support idempotency for payments, imports, and webhook processing.

## MVP Scope

### Phase 1: Operational launch

- Tenant setup, staff invitations, RBAC, email login, and Google/Microsoft SSO.
- Student profiles, admissions, courses, batches, enrollment, and CSV import.
- Invoice schedules, manual payments, online checkout, receipts, and overdue dashboard.
- Required document upload/review.
- Attendance, progress summary, notifications, audit log, and essential exports.

### Phase 2: Institute automation

- SAML SSO, MFA, automated reminders, assessments, certificates, calendar integration, custom fields, and scheduled reports.

### Phase 3: Scale and intelligence

- Parent/sponsor portal, advanced analytics, waitlists, mobile app/PWA enhancements, payment reconciliation, multi-country tax support, and configurable workflow automation.

## Definition of Done

- Staff can create an institute, invite users, configure SSO, add a course and batch, enroll a student, collect a payment, review documents, record attendance, and issue a completion certificate.
- Students can sign in, view their status, see what is due, upload required documents, download receipts, and understand their next action.
- Unauthorized users cannot view cross-tenant data or private documents.
- Payment webhooks are idempotent and reconcile correctly after retries.
- Critical workflows have unit, integration, authorization, and end-to-end tests.
- The app has accessible loading, empty, error, and success states and works on desktop and mobile widths.
- Backups, monitoring, audit logs, and a support/admin runbook are in place before production launch.

## Suggested Repository Structure

```text
apps/
  web/                         Next.js student and staff portal
  api/                         FastAPI API and webhook handlers
packages/
  ui/                          Shared accessible components
  config/                      TypeScript, ESLint, and environment schemas
  contracts/                   OpenAPI types and shared Zod schemas
  database/                    Prisma schema, migrations, and seed data
  jobs/                        Queue processors and scheduled tasks
  e2e/                         Playwright workflows
docs/
  architecture.md
  security.md
  runbook.md
```

## Delivery Notes

Start with a modular monolith and a single PostgreSQL database. Keep module boundaries explicit so the product can split services later only when scale or team ownership justifies it. Use seeded demo data and a role switcher in non-production environments so stakeholders can test the full institute and student experience quickly.
