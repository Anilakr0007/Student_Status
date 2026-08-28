from __future__ import annotations

from io import BytesIO
from typing import Annotated, Literal
from uuid import UUID, uuid4

import polars as pl
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field


class Student(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: UUID
    student_code: str = Field(pattern=r"^STU-[0-9]{4}$")
    initials: str = Field(min_length=2, max_length=3)
    name: str
    email: str
    phone: str = Field(pattern=r"^\+91-[0-9]{10}$")
    date_of_birth: str
    city: str
    emergency_contact_name: str
    emergency_contact_phone: str = Field(pattern=r"^\+91-[0-9]{10}$")
    course: str
    batch: str
    enrollment_date: str
    fee_plan: str
    total_fee: float = Field(ge=0)
    paid_amount: float = Field(ge=0)
    status: Literal["Paid", "Due soon", "Overdue"]
    balance: float = Field(ge=0)


class DashboardSummary(BaseModel):
    total_students: int
    collected_this_month: float
    active_courses: int
    average_attendance: float
    overdue_payments: int
    documents_for_review: int
    currency_code: Literal["INR"] = "INR"


class SsoStartResponse(BaseModel):
    provider: Literal["microsoft", "google"]
    state: str
    message: str


class PaymentSummary(BaseModel):
    student_id: UUID
    student_name: str
    course: str
    status: Literal["Due soon", "Overdue"]
    amount_due: float = Field(ge=0)


class PaymentResponse(BaseModel):
    items: list[PaymentSummary]
    total_outstanding: float = Field(ge=0)
    currency_code: Literal["INR"] = "INR"


class StudentMe(BaseModel):
    id: UUID
    student_code: str
    name: str
    email: str
    phone: str
    date_of_birth: str
    city: str
    emergency_contact_name: str
    emergency_contact_phone: str
    course: str
    batch: str
    enrollment_date: str
    fee_plan: str
    total_fee: float
    paid_amount: float
    status: Literal["Active", "Paused", "Completed"]
    balance: float = Field(ge=0)
    currency_code: Literal["INR"] = "INR"


STUDENTS: tuple[Student, ...] = (
    Student(id=uuid4(), student_code="STU-1001", initials="JM", name="Jordan Mitchell", email="jordan.mitchell@email.com", phone="+91-9876543210", date_of_birth="1998-05-12", city="Bengaluru", emergency_contact_name="Maya Mitchell", emergency_contact_phone="+91-9876501234", course="Product Design", batch="PD-04 · Spring 2025", enrollment_date="2025-01-12", fee_plan="Full payment", total_fee=85000, paid_amount=85000, status="Paid", balance=0),
    Student(id=uuid4(), student_code="STU-1002", initials="SK", name="Sana Khan", email="sana.khan@email.com", phone="+91-9876543211", date_of_birth="2000-08-21", city="Hyderabad", emergency_contact_name="Aamir Khan", emergency_contact_phone="+91-9876501235", course="Full-stack Engineering", batch="FE-12 · Spring 2025", enrollment_date="2025-01-18", fee_plan="Monthly · 6 instalments", total_fee=120000, paid_amount=80000, status="Due soon", balance=40000),
    Student(id=uuid4(), student_code="STU-1003", initials="OL", name="Owen Lee", email="owen.lee@email.com", phone="+91-9876543212", date_of_birth="1997-02-04", city="Chennai", emergency_contact_name="Anita Lee", emergency_contact_phone="+91-9876501236", course="Data Analytics", batch="DA-08 · Winter 2025", enrollment_date="2024-11-04", fee_plan="Full payment", total_fee=95000, paid_amount=95000, status="Paid", balance=0),
    Student(id=uuid4(), student_code="STU-1004", initials="NA", name="Nia Adams", email="nia.adams@email.com", phone="+91-9876543213", date_of_birth="1999-11-19", city="Pune", emergency_contact_name="Chris Adams", emergency_contact_phone="+91-9876501237", course="Product Design", batch="PD-04 · Spring 2025", enrollment_date="2025-01-12", fee_plan="Monthly · 6 instalments", total_fee=85000, paid_amount=65000, status="Overdue", balance=20000),
    Student(id=uuid4(), student_code="STU-1005", initials="RP", name="Ravi Patel", email="ravi.patel@email.com", phone="+91-9876543214", date_of_birth="1998-09-30", city="Mumbai", emergency_contact_name="Kiran Patel", emergency_contact_phone="+91-9876501238", course="Full-stack Engineering", batch="FE-11 · Winter 2025", enrollment_date="2024-11-10", fee_plan="Full payment", total_fee=120000, paid_amount=120000, status="Paid", balance=0),
)

app = FastAPI(
    title="Student Status API",
    version="0.1.0",
    summary="Institute operations API for students, payments, courses, and documents",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://localhost:5500", "http://127.0.0.1:5500", "null"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


def students_frame(students: tuple[Student, ...] = STUDENTS) -> pl.DataFrame:
    return pl.DataFrame([student.model_dump(mode="json") for student in students])


@app.get("/api/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "student-status-api"}


@app.get("/api/dashboard/summary", response_model=DashboardSummary, tags=["dashboard"])
async def dashboard_summary() -> DashboardSummary:
    frame = students_frame()
    overdue = frame.filter(pl.col("status") == "Overdue")
    return DashboardSummary(
        total_students=frame.height,
        collected_this_month=42800.0,
        active_courses=14,
        average_attendance=91.4,
        overdue_payments=overdue.height,
        documents_for_review=8,
    )


@app.get("/api/me", response_model=StudentMe, tags=["student portal"])
async def current_student() -> StudentMe:
    student = STUDENTS[0]
    return StudentMe(
        id=student.id,
        student_code=student.student_code,
        name=student.name,
        email=student.email,
        phone=student.phone,
        date_of_birth=student.date_of_birth,
        city=student.city,
        emergency_contact_name=student.emergency_contact_name,
        emergency_contact_phone=student.emergency_contact_phone,
        course=student.course,
        batch=student.batch,
        enrollment_date=student.enrollment_date,
        fee_plan=student.fee_plan,
        total_fee=student.total_fee,
        paid_amount=student.paid_amount,
        status="Active",
        balance=student.balance,
    )


@app.get("/api/students", response_model=list[Student], tags=["students"])
async def list_students(
    search: Annotated[str | None, Query(max_length=100)] = None,
    status: Annotated[Literal["Paid", "Due soon", "Overdue"] | None, Query()] = None,
) -> list[Student]:
    frame = students_frame()
    if search:
        term = search.strip().lower()
        frame = frame.filter(
            pl.any_horizontal(
                pl.col("name").str.to_lowercase().str.contains(term, literal=True),
                pl.col("email").str.to_lowercase().str.contains(term, literal=True),
                pl.col("course").str.to_lowercase().str.contains(term, literal=True),
            )
        )
    if status:
        frame = frame.filter(pl.col("status") == status)
    return [Student.model_validate(row) for row in frame.to_dicts()]


@app.get("/api/students/export.csv", tags=["students"])
async def export_students() -> StreamingResponse:
    csv_bytes = students_frame().write_csv().encode("utf-8")
    return StreamingResponse(
        BytesIO(csv_bytes),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=students.csv"},
    )


@app.get("/api/payments", response_model=PaymentResponse, tags=["payments"])
async def list_payments() -> PaymentResponse:
    frame = students_frame().filter(pl.col("balance") > 0).select(
        pl.col("id").alias("student_id"),
        pl.col("name").alias("student_name"),
        "course",
        "status",
        pl.col("balance").alias("amount_due"),
    )
    return PaymentResponse(items=[PaymentSummary.model_validate(row) for row in frame.to_dicts()], total_outstanding=frame["amount_due"].sum())


@app.get("/api/documents", tags=["documents"])
async def list_documents() -> dict[str, object]:
    return {
        "pending_review": 8,
        "expired": 3,
        "completion_rate": 83.0,
        "items": [
            {"student": "Sana Khan", "type": "Identity proof", "status": "under_review"},
            {"student": "Nia Adams", "type": "Certificate", "status": "under_review"},
        ],
    }


@app.post("/api/auth/sso/{provider}/start", response_model=SsoStartResponse, tags=["auth"])
async def start_sso(provider: Literal["microsoft", "google"]) -> SsoStartResponse:
    return SsoStartResponse(
        provider=provider,
        state=str(uuid4()),
        message="Demo SSO start. Configure an OIDC provider before production use.",
    )
