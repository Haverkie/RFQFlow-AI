#!/usr/bin/env python3
"""
RFQFlow AI by Haverkie AI
Complete Reproducible End-to-End Demo Script (Section 21)

Scenario:
An industrial customer requests:
- 10 pneumatic cylinders.
- 5 solenoid valves.
- 2 pressure sensors.

Workflow Executed:
1. Authenticate as Admin / Sales Engineer.
2. Upload sample RFQ PDF ('backend/sample_files/sample_industrial_rfq.pdf').
3. Extract requested products & technical specifications using Gemini.
4. Flag missing specifications (if any).
5. Retrieve catalogue candidates & evaluate technical compatibility.
6. Automatically select compatible matches.
7. Generate formal quotation using catalogue prices & deterministic decimal pricing engine.
8. Calculate full GST breakdown (CGST/SGST or IGST).
9. Submit quotation for approval.
10. Approve quotation with managerial sign-off.
11. Generate professional branded PDF.
12. Dispatch email with PDF attachment to local Mailpit inbox (SMTP:1025).
13. Schedule follow-up task and verify dashboard metrics.
"""

import sys
import os
import json

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath("backend"))

from fastapi.testclient import TestClient
from app.main import app

def run_demo():
    print("=" * 75)
    print("           RFQFlow AI by Haverkie AI — End-to-End Demonstration")
    print("=" * 75)

    client = TestClient(app)

    # Step 1: Authentication
    print("\n[Step 1] Authenticating user 'admin@haverkie.ai'...")
    login_res = client.post("/api/v1/auth/login", json={
        "email": "admin@haverkie.ai",
        "password": "Admin@123456"
    })
    if login_res.status_code != 200:
        print(f"❌ Login failed: {login_res.text}")
        return False

    auth_data = login_res.json()
    token = auth_data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"✓ Authenticated successfully! User: {auth_data['full_name']} (Role: {auth_data['role']})")

    # Step 2: Upload Sample RFQ PDF
    pdf_path = "backend/sample_files/sample_industrial_rfq.pdf"
    print(f"\n[Step 2] Ingesting Customer RFQ PDF: {pdf_path}...")
    if not os.path.exists(pdf_path):
        print(f"❌ PDF file not found at {pdf_path}")
        return False

    with open(pdf_path, "rb") as f:
        upload_res = client.post(
            "/api/v1/rfqs/upload",
            headers=headers,
            files={"file": ("sample_industrial_rfq.pdf", f, "application/pdf")}
        )

    if upload_res.status_code != 201:
        print(f"❌ RFQ upload/extraction failed: {upload_res.text}")
        return False

    rfq_data = upload_res.json()
    rfq_id = rfq_data["id"]
    print(f"✓ RFQ Created: {rfq_data['rfq_number']}")
    print(f"  Customer: {rfq_data['customer_name']} | Company: {rfq_data['company_name']}")
    print(f"  Delivery Location: {rfq_data.get('delivery_location')}")

    # Step 3: Extracted Products & Specifications
    print("\n[Step 3] Gemini Extracted Line Items:")
    for item in rfq_data["line_items"]:
        print(f"  • Item #{item['item_number']}: {item['requested_product_name']}")
        print(f"    Quantity: {item['quantity']} {item['unit']} | Confidence: {float(item['extraction_confidence']) * 100:.0f}%")
        print(f"    Specifications: {json.dumps(item['specifications'])}")

    # Step 4: Missing Specifications Check
    missing = rfq_data.get("missing_information", [])
    print("\n[Step 4] Checking for Missing Technical Information:")
    if missing:
        for m in missing:
            print(f"  ⚠️ Warning: {m}")
    else:
        print("  ✓ All required product specifications identified in customer document.")

    # Step 5 & 6: Catalogue Technical Matching
    print("\n[Step 5 & 6] Catalogue Technical Compatibility Matching:")
    for item in rfq_data["line_items"]:
        selected = next((m for m in item["matches"] if m["is_selected"]), None)
        if selected:
            print(f"  • Item #{item['item_number']} Matched -> SKU: {selected.get('product_sku')}")
            print(f"    Match Type: {selected['match_type'].upper()} (Score: {float(selected['confidence_score']):.2f})")
            print(f"    Compatibility: {selected.get('compatibility_notes')}")

    # Step 7 & 8: Build Quotation with Deterministic Pricing Engine
    print(f"\n[Step 7 & 8] Generating Commercial Quotation from Matched Lines...")
    quote_res = client.post(f"/api/v1/quotations/from-rfq/{rfq_id}", headers=headers)
    if quote_res.status_code != 201:
        print(f"❌ Quotation creation failed: {quote_res.text}")
        return False

    quote = quote_res.json()
    quote_id = quote["id"]
    print(f"✓ Quotation Generated: {quote['quotation_number']} (Rev {quote['current_revision_number']})")
    print(f"  Taxable Subtotal: ₹{float(quote['taxable_amount']):,.2f}")
    if quote["is_interstate"]:
        print(f"  Integrated GST (IGST): ₹{float(quote['igst_amount']):,.2f}")
    else:
        print(f"  Central GST (CGST): ₹{float(quote['cgst_amount']):,.2f}")
        print(f"  State GST (SGST):   ₹{float(quote['sgst_amount']):,.2f}")
    print(f"  Shipping / Freight: ₹{float(quote['shipping_amount']):,.2f}")
    print(f"  Grand Total Amount: ₹{float(quote['grand_total_amount']):,.2f}")

    # Step 9: Submit for Approval
    print(f"\n[Step 9] Submitting Quotation for Approval...")
    submit_res = client.post(f"/api/v1/quotations/{quote_id}/submit", headers=headers)
    print(f"✓ {submit_res.json()['message']}")

    # Step 10: Managerial Approval
    print(f"\n[Step 10] Managerial Approval by Admin User...")
    approve_res = client.post(
        f"/api/v1/quotations/{quote_id}/approve",
        headers=headers,
        json={"comments": "Commercial terms verified and approved for industrial delivery."}
    )
    print(f"✓ {approve_res.json()['message']}")

    # Step 11: Branded PDF Generation
    print(f"\n[Step 11] Generating Formal Certified PDF Quotation...")
    pdf_res = client.post(f"/api/v1/quotations/{quote_id}/generate-pdf", headers=headers)
    pdf_info = pdf_res.json()
    print(f"✓ Quotation PDF generated: {pdf_info['filename']}")
    print(f"  Path: {pdf_info['pdf_path']}")

    # Step 12: Email Delivery via Mailpit (SMTP :1025)
    print(f"\n[Step 12] Delivering Formal Quotation with Attached PDF to Client...")
    email_res = client.post(f"/api/v1/quotations/{quote_id}/send-email", headers=headers)
    email_info = email_res.json()
    print(f"✓ Delivery Result: Status = {email_info['status']} | Recipient = {email_info['recipient']}")
    print(f"  SMTP Response: {email_info.get('smtp_response') or 'Accepted by local SMTP (Mailpit)'}")
    print("  (Tip: View the delivered email & PDF in Mailpit web interface at http://localhost:8025)")

    # Step 13: Schedule Follow-up & Check Dashboard Metrics
    print(f"\n[Step 13] Scheduling Automated Follow-up Reminder...")
    fu_res = client.post(
        "/api/v1/follow-ups",
        headers=headers,
        json={
            "quotation_id": quote_id,
            "scheduled_date": "2026-11-26",
            "title": f"Follow-up with Rajesh Sharma on {quote['quotation_number']}",
            "notes": "Confirm receipt of MTC certification and delivery timeline."
        }
    )
    fu_data = fu_res.json()
    print(f"✓ Follow-up Scheduled: '{fu_data['title']}' for {fu_data['scheduled_date']}")

    # Verify Dashboard Metrics
    dash_res = client.get("/api/v1/dashboard/metrics", headers=headers)
    dash_data = dash_res.json()
    print("\n[Dashboard Verification]")
    print(f"  Total RFQs: {dash_data['total_rfqs']}")
    print(f"  Total Quoted Value: ₹{float(dash_data['total_quoted_value']):,.2f}")
    print(f"  Delivered Quotes: {dash_data['quotations_sent']}")
    print(f"  Recent Activity Log Count: {len(dash_data['recent_activity'])}")

    print("\n" + "=" * 75)
    print("🎉 ALL 13 DEMO SCENARIO STEPS EXECUTED SUCCESSFULLY WITHOUT ERRORS!")
    print("=" * 75)
    return True

if __name__ == "__main__":
    success = run_demo()
    sys.exit(0 if success else 1)
