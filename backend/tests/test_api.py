from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_student_search_uses_polars_filter() -> None:
    response = client.get("/api/students", params={"search": "sana"})
    assert response.status_code == 200
    assert [student["name"] for student in response.json()] == ["Sana Khan"]


def test_dashboard_summary() -> None:
    response = client.get("/api/dashboard/summary")
    assert response.status_code == 200
    assert response.json()["total_students"] == 5
    assert response.json()["overdue_payments"] == 1
    assert response.json()["currency_code"] == "INR"


def test_current_student_does_not_expose_directory_fields() -> None:
    response = client.get("/api/me")
    assert response.status_code == 200
    payload = response.json()
    assert payload["name"] == "Jordan Mitchell"
    assert "students" not in payload
    assert "payments" not in payload
    assert "documents" not in payload
    assert payload["phone"].startswith("+91-")
    assert payload["total_fee"] == 85000
    assert payload["fee_plan"] == "Full payment"
    assert payload["currency_code"] == "INR"


def test_profile_summary_has_consistent_sections() -> None:
    response = client.get("/api/me/profile")
    assert response.status_code == 200
    payload = response.json()
    assert payload["profile_version"] == "1.0"
    assert payload["identity"]["name"] == "Jordan Mitchell"
    assert payload["enrollment"]["course"] == "Product Design"
    assert payload["finance"]["balance"] == 0
    assert payload["activity"]["documents_total"] == 2
    assert payload["activity"]["attendance_percent"] in (None, 100.0)


def test_payment_contract_uses_inr_amount_fields() -> None:
    response = client.get("/api/payments")
    assert response.status_code == 200
    assert response.json()["total_outstanding"] == 60000
    assert response.json()["currency_code"] == "INR"
    assert "amount_due" in response.json()["items"][0]


def test_student_csv_export() -> None:
    response = client.get("/api/students/export.csv")
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert "Jordan Mitchell" in response.text


def test_sso_start() -> None:
    response = client.post("/api/auth/sso/microsoft/start")
    assert response.status_code == 200
    assert response.json()["provider"] == "microsoft"


def test_create_student_and_record_payment() -> None:
    student = {
        "student_code": f"STU-{uuid4().int % 9000 + 1000:04d}",
        "initials": "TS",
        "name": "Test Student",
        "email": f"test.student.{uuid4().hex[:8]}@example.com",
        "phone": "+91-9000000000",
        "date_of_birth": "2001-01-01",
        "city": "Bengaluru",
        "emergency_contact_name": "Test Contact",
        "emergency_contact_phone": "+91-9000000001",
        "course": "Product Design",
        "batch": "PD-05",
        "enrollment_date": "2026-08-28",
        "fee_plan": "Full payment",
        "total_fee": 50000,
        "paid_amount": 0,
    }
    response = client.post("/api/students", json=student)
    assert response.status_code == 201
    created = response.json()
    payment = client.post(f"/api/students/{created['id']}/payments", json={"amount": 50000, "method": "upi", "paid_on": "2026-08-28"})
    assert payment.status_code == 201
    assert payment.json()["status"] == "Paid"
    assert payment.json()["balance"] == 0
