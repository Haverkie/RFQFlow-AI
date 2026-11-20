import os
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_auth_login_admin():
    response = client.post("/api/v1/auth/login", json={
        "email": "admin@haverkie.ai",
        "password": "Admin@123456"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["role"] == "admin"
    assert data["email"] == "admin@haverkie.ai"


def test_auth_login_sales_user():
    response = client.post("/api/v1/auth/login", json={
        "email": "sales@haverkie.ai",
        "password": "Sales@123456"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["role"] == "sales_user"


def test_auth_invalid_password():
    response = client.post("/api/v1/auth/login", json={
        "email": "admin@haverkie.ai",
        "password": "WrongPassword999"
    })
    assert response.status_code == 401


def test_get_current_user_profile():
    login_res = client.post("/api/v1/auth/login", json={
        "email": "admin@haverkie.ai",
        "password": "Admin@123456"
    })
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    res = client.get("/api/v1/auth/me", headers=headers)
    assert res.status_code == 200
    assert res.json()["email"] == "admin@haverkie.ai"


def test_product_catalogue_seeded():
    login_res = client.post("/api/v1/auth/login", json={
        "email": "admin@haverkie.ai",
        "password": "Admin@123456"
    })
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    res = client.get("/api/v1/products", headers=headers)
    assert res.status_code == 200
    products = res.json()
    assert len(products) >= 30


def test_rfq_pdf_upload_and_extraction():
    login_res = client.post("/api/v1/auth/login", json={
        "email": "admin@haverkie.ai",
        "password": "Admin@123456"
    })
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    pdf_path = "backend/sample_files/sample_industrial_rfq.pdf"
    assert os.path.exists(pdf_path)

    with open(pdf_path, "rb") as f:
        response = client.post(
            "/api/v1/rfqs/upload",
            headers=headers,
            files={"file": ("sample_industrial_rfq.pdf", f, "application/pdf")}
        )

    assert response.status_code == 201
    rfq_data = response.json()
    assert rfq_data["company_name"] == "Apex Industrial Machinery Ltd."
    assert len(rfq_data["line_items"]) == 3
    assert rfq_data["status"] == "matched"

    rfq_id = rfq_data["id"]

    # Build Quotation directly from RFQ
    quote_res = client.post(f"/api/v1/quotations/from-rfq/{rfq_id}", headers=headers)
    assert quote_res.status_code == 201
    quote_data = quote_res.json()
    assert quote_data["status"] == "draft"
    assert float(quote_data["grand_total_amount"]) > 0

    quote_id = quote_data["id"]

    # Submit for approval
    submit_res = client.post(f"/api/v1/quotations/{quote_id}/submit", headers=headers)
    assert submit_res.status_code == 200

    # Approve (admin role)
    approve_res = client.post(
        f"/api/v1/quotations/{quote_id}/approve",
        headers=headers,
        json={"comments": "Approved for dispatch to Apex Industrial."}
    )
    assert approve_res.status_code == 200

    # Generate PDF
    pdf_res = client.post(f"/api/v1/quotations/{quote_id}/generate-pdf", headers=headers)
    assert pdf_res.status_code == 200
    assert "pdf_path" in pdf_res.json()

    # Send Email (delivers to local Mailpit in dev)
    email_res = client.post(f"/api/v1/quotations/{quote_id}/send-email", headers=headers)
    assert email_res.status_code == 200
    assert email_res.json()["status"] in ["sent", "failed", "simulated"]

    # Create Follow-up
    fu_res = client.post(
        "/api/v1/follow-ups",
        headers=headers,
        json={
            "quotation_id": quote_id,
            "scheduled_date": "2026-11-25",
            "title": "Follow up on Apex RFQ-2026-APX01 Quote",
            "notes": "Check with Rajesh Sharma regarding commercial approval."
        }
    )
    assert fu_res.status_code == 201
    assert fu_res.json()["title"] == "Follow up on Apex RFQ-2026-APX01 Quote"

    # Dashboard metrics verification
    dash_res = client.get("/api/v1/dashboard/metrics", headers=headers)
    assert dash_res.status_code == 200
    dash_data = dash_res.json()
    assert dash_data["total_rfqs"] >= 1
    assert float(dash_data["total_quoted_value"]) > 0
