from __future__ import annotations

from io import BytesIO
from contextlib import asynccontextmanager
import sqlite3
from typing import Annotated, Literal
from uuid import UUID, uuid4

import polars as pl
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.database import connect, init_db, row_to_dict

Currency = Literal["INR"]
StudentStatus = Literal["Paid", "Due soon", "Overdue"]


class Student(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    student_code: str
    initials: str
    name: str
    email: EmailStr
    phone: str = Field(pattern=r"^\+91-[0-9]{10}$")
    date_of_birth: str
    city: str
    emergency_contact_name: str
    emergency_contact_phone: str = Field(pattern=r"^\+91-[0-9]{10}$")
    course: str
    batch: str
    enrollment_date: str
    fee_plan: str
    total_fee: int = Field(ge=0)
    paid_amount: int = Field(ge=0)
    status: StudentStatus
    balance: int = Field(ge=0)


class StudentCreate(BaseModel):
    student_code: str = Field(pattern=r"^STU-[0-9]{4}$")
    initials: str = Field(min_length=2, max_length=3)
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str = Field(pattern=r"^\+91-[0-9]{10}$")
    date_of_birth: str
    city: str
    emergency_contact_name: str
    emergency_contact_phone: str = Field(pattern=r"^\+91-[0-9]{10}$")
    course: str
    batch: str
    enrollment_date: str
    fee_plan: str
    total_fee: int = Field(ge=0)
    paid_amount: int = Field(ge=0)


class PaymentCreate(BaseModel):
    amount: int = Field(gt=0)
    method: Literal["upi", "card", "bank_transfer", "cash"]
    reference: str | None = Field(default=None, max_length=100)
    paid_on: str


class PaymentSummary(BaseModel):
    student_id: UUID
    student_name: str
    course: str
    status: Literal["Due soon", "Overdue"]
    amount_due: int = Field(ge=0)


class PaymentResponse(BaseModel):
    items: list[PaymentSummary]
    total_outstanding: int = Field(ge=0)
    currency_code: Currency = "INR"


class StudentMe(Student):
    currency_code: Currency = "INR"


class ProfileIdentity(BaseModel):
    id: UUID
    student_code: str
    initials: str
    name: str
    email: EmailStr
    phone: str
    city: str


class ProfileEnrollment(BaseModel):
    course: str
    batch: str
    enrollment_date: str
    status: str


class ProfileFinance(BaseModel):
    currency_code: Currency = "INR"
    total_fee: int = Field(ge=0)
    paid_amount: int = Field(ge=0)
    balance: int = Field(ge=0)
    payment_status: StudentStatus


class ProfileActivity(BaseModel):
    attendance_percent: float | None = Field(default=None, ge=0, le=100)
    documents_total: int = Field(ge=0)
    documents_approved: int = Field(ge=0)
    completion_percent: float | None = Field(default=None, ge=0, le=100)


class ProfileSummary(BaseModel):
    profile_version: str = "1.0"
    identity: ProfileIdentity
    enrollment: ProfileEnrollment
    finance: ProfileFinance
    activity: ProfileActivity


class DashboardSummary(BaseModel):
    total_students: int
    collected_this_month: int
    active_courses: int
    average_attendance: float
    overdue_payments: int
    documents_for_review: int
    currency_code: Currency = "INR"


class SsoStartResponse(BaseModel):
    provider: Literal["microsoft", "google"]
    state: str
    message: str


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Student Status API", version="1.0.0", summary="Institute operations API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://localhost:5500", "http://127.0.0.1:5500", "null"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["*"],
)


def get_students() -> list[Student]:
    with connect() as connection:
        return [Student.model_validate(row_to_dict(row)) for row in connection.execute("SELECT * FROM students ORDER BY name")]


def find_student(student_id: UUID) -> Student:
    with connect() as connection:
        row = connection.execute("SELECT * FROM students WHERE id = ?", (str(student_id),)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return Student.model_validate(row_to_dict(row))


def build_profile_summary(student: Student) -> ProfileSummary:
    with connect() as connection:
        attendance = connection.execute(
            "SELECT COUNT(*) AS total, SUM(status = 'present') AS present FROM attendance WHERE student_id = ?",
            (str(student.id),),
        ).fetchone()
        documents = connection.execute(
            "SELECT COUNT(*) AS total, SUM(status = 'approved') AS approved FROM documents WHERE student_id = ?",
            (str(student.id),),
        ).fetchone()

    attendance_total = attendance["total"] or 0
    documents_total = documents["total"] or 0
    return ProfileSummary(
        identity=ProfileIdentity(
            id=student.id,
            student_code=student.student_code,
            initials=student.initials,
            name=student.name,
            email=student.email,
            phone=student.phone,
            city=student.city,
        ),
        enrollment=ProfileEnrollment(
            course=student.course,
            batch=student.batch,
            enrollment_date=student.enrollment_date,
            status=student.status,
        ),
        finance=ProfileFinance(
            total_fee=student.total_fee,
            paid_amount=student.paid_amount,
            balance=student.balance,
            payment_status=student.status,
        ),
        activity=ProfileActivity(
            attendance_percent=round((attendance["present"] or 0) / attendance_total * 100, 1) if attendance_total else None,
            documents_total=documents_total,
            documents_approved=documents["approved"] or 0,
        ),
    )


@app.get("/api/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "student-status-api", "database": "sqlite"}


@app.get("/api/dashboard/summary", response_model=DashboardSummary, tags=["dashboard"])
async def dashboard_summary() -> DashboardSummary:
    students = get_students()
    frame = pl.DataFrame([student.model_dump(mode="json") for student in students])
    return DashboardSummary(total_students=frame.height, collected_this_month=4280000, active_courses=14, average_attendance=91.4, overdue_payments=frame.filter(pl.col("status") == "Overdue").height, documents_for_review=8)


@app.get("/api/me", response_model=StudentMe, tags=["student portal"])
async def current_student() -> StudentMe:
    return StudentMe.model_validate(get_students()[0].model_dump())


@app.get("/api/me/profile", response_model=ProfileSummary, tags=["student portal"])
async def current_profile() -> ProfileSummary:
    return build_profile_summary(get_students()[0])


@app.get("/api/students/{student_id}/profile", response_model=ProfileSummary, tags=["students"])
async def student_profile(student_id: UUID) -> ProfileSummary:
    return build_profile_summary(find_student(student_id))


@app.get("/api/students", response_model=list[Student], tags=["students"])
async def list_students(search: Annotated[str | None, Query(max_length=100)] = None, status: Annotated[StudentStatus | None, Query()] = None) -> list[Student]:
    students = get_students()
    if search:
        term = search.strip().lower()
        students = [student for student in students if term in f"{student.name} {student.email} {student.course}".lower()]
    if status:
        students = [student for student in students if student.status == status]
    return students


@app.post("/api/students", response_model=Student, status_code=201, tags=["students"])
async def create_student(payload: StudentCreate) -> Student:
    if payload.paid_amount > payload.total_fee:
        raise HTTPException(status_code=422, detail="Paid amount cannot exceed total fee")
    student_id = uuid4()
    status: StudentStatus = "Paid" if payload.paid_amount == payload.total_fee else "Due soon"
    with connect() as connection:
        try:
            connection.execute("""INSERT INTO students (id, student_code, initials, name, email, phone, date_of_birth, city, emergency_contact_name, emergency_contact_phone, course, batch, enrollment_date, fee_plan, total_fee, paid_amount, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", (str(student_id), payload.student_code, payload.initials, payload.name, str(payload.email), payload.phone, payload.date_of_birth, payload.city, payload.emergency_contact_name, payload.emergency_contact_phone, payload.course, payload.batch, payload.enrollment_date, payload.fee_plan, payload.total_fee, payload.paid_amount, status))
        except sqlite3.IntegrityError as error:
            raise HTTPException(status_code=409, detail="Student code or email already exists") from error
    return find_student(student_id)


@app.get("/api/students/export.csv", tags=["students"])
async def export_students() -> StreamingResponse:
    frame = pl.DataFrame([student.model_dump(mode="json") for student in get_students()])
    return StreamingResponse(BytesIO(frame.write_csv().encode()), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=students.csv"})


@app.get("/api/payments", response_model=PaymentResponse, tags=["payments"])
async def list_payments() -> PaymentResponse:
    items = [PaymentSummary(student_id=student.id, student_name=student.name, course=student.course, status=student.status, amount_due=student.balance) for student in get_students() if student.balance > 0]
    return PaymentResponse(items=items, total_outstanding=sum(item.amount_due for item in items))


@app.post("/api/students/{student_id}/payments", response_model=Student, status_code=201, tags=["payments"])
async def record_payment(student_id: UUID, payload: PaymentCreate) -> Student:
    student = find_student(student_id)
    if payload.amount > student.balance:
        raise HTTPException(status_code=422, detail="Payment cannot exceed outstanding balance")
    new_paid = student.paid_amount + payload.amount
    new_status: StudentStatus = "Paid" if new_paid == student.total_fee else "Due soon"
    with connect() as connection:
        connection.execute("UPDATE students SET paid_amount = ?, status = ? WHERE id = ?", (new_paid, new_status, str(student_id)))
        connection.execute("INSERT INTO payments (id, student_id, amount, method, reference, paid_on) VALUES (?, ?, ?, ?, ?, ?)", (str(uuid4()), str(student_id), payload.amount, payload.method, payload.reference, payload.paid_on))
    return find_student(student_id)


@app.get("/api/documents", tags=["documents"])
async def list_documents() -> dict[str, object]:
    with connect() as connection:
        rows = [dict(row) for row in connection.execute("SELECT d.id, s.name AS student, d.document_type AS type, d.status, d.file_name FROM documents d JOIN students s ON s.id = d.student_id ORDER BY d.created_at DESC")]
    return {"pending_review": sum(row["status"] == "under_review" for row in rows), "expired": sum(row["status"] == "expired" for row in rows), "items": rows}


@app.post("/api/auth/sso/{provider}/start", response_model=SsoStartResponse, tags=["auth"])
async def start_sso(provider: Literal["microsoft", "google"]) -> SsoStartResponse:
    return SsoStartResponse(provider=provider, state=str(uuid4()), message="Demo SSO start. Configure an OIDC provider before production use.")
