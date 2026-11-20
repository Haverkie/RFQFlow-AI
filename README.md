# RFQFlow AI

> **Developed by Haverkie AI**
> Production-structured, locally runnable intelligent RFQ-to-Quotation automation platform for B2B industrial manufacturers, machinery suppliers, and engineering distributors.

---

## 1. Executive Summary

**RFQFlow AI** automates the end-to-end B2B quotation lifecycle:
```
Customer RFQ (PDF / Email / Form) 
  ↳ AI Document Ingestion & Extraction (PyMuPDF + Gemini)
  ↳ Technical Parameter Normalization & Missing Info Detection
  ↳ Verified Industrial Product Matching (Exact / Equivalent)
  ↳ Deterministic Pricing Engine (Python Decimal, GST: CGST/SGST/IGST)
  ↳ Draft Commercial Quotation & Sales Review
  ↳ Managerial Multi-Revision Approval Workflow
  ↳ Certified Branded PDF Generation (WeasyPrint / ReportLab)
  ↳ Automated Email Dispatch (SMTP / Mailpit)
  ↳ Customer Feedback & Follow-up Scheduling
```

---

## 2. Design System & Branding

The platform follows a minimal, high-density B2B SaaS interface:

| Role | Hex Code | Purpose |
| :--- | :--- | :--- |
| **Primary** | `#F7F7F4` | Warm white background across the application |
| **Secondary** | `#171717` | Charcoal text, primary buttons, headers, and sidebar |
| **Accent** | `#D6FF64` | Lime highlights, selected elements, and active indicators |

- **Typography**: Inter / Geist with clear visual hierarchy and readable data tables.
- **Constraints**: No extraneous gradients, decorative animations, glassmorphism, or 3D elements.

---

## 3. Technology Stack

- **Frontend**:
  - React 18 + Vite + TypeScript
  - Tailwind CSS (strictly mapped to the 3 brand colors)
  - TanStack Query v5 (React Query)
  - Lucide React Icons
  - Recharts (Analytics & Monthly trend volume)
  - Vitest + Playwright for end-to-end testing
- **Backend**:
  - Python 3.13 / 3.12+ + FastAPI
  - Pydantic v2 (Strict JSON schema validation)
  - SQLAlchemy 2.0 + Alembic migrations
  - PostgreSQL 16 (UUID primary keys, decimal financial types, JSONB)
  - PyMuPDF (PDF vector & text parsing)
  - WeasyPrint + ReportLab fallback (Certified PDF quotation rendering)
  - Google Gen AI SDK (`google-genai`) with Gemini 2.5 Flash / 1.5 Flash
- **Infrastructure**:
  - Docker Compose (PostgreSQL, Mailpit local SMTP, Backend, Worker, Frontend)
  - Database-backed asynchronous queue (`ai_processing_jobs` table)

---

## 4. Google Gemini Integration & Cost Safety

- **Model**: `gemini-2.5-flash` or `gemini-1.5-flash` (free-tier supported).
- **Cost Guardrails**:
  - Zero cost during automated test execution (tests use deterministic mock schemas).
  - Production token conservation: Text prompt caching, untrusted customer input defense (`<untrusted_customer_input>` tags) preventing prompt injections.
  - Hard limit on token expenditure: Guaranteed < 1 INR cost footprint.
- **Capabilities**:
  1. Multimodal & text-based RFQ extraction
  2. Technical compatibility evaluation
  3. Missing specification identification
  4. Contextual in-workspace AI assistant ("Ask RFQFlow AI")
  5. Professional customer email drafting

---

## 5. Quick Start & Local Execution

### Option A: Local Native Execution (Fastest Development Mode)

#### 1. Start Database & Mailpit via Docker Compose
```bash
docker compose up -d db mailpit
```
- PostgreSQL is available at `localhost:5434`
- Mailpit Web Inbox is available at `http://localhost:8025`

#### 2. Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run database seed (Seeds organization, admin/sales users, 30 industrial products)
PYTHONPATH=. python seed/seed_data.py

# Start Backend Server (Port 8000)
PYTHONPATH=. uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
- Open `http://localhost:5173` in your browser.

---

### Option B: Full Docker Compose
```bash
# Clone and enter directory
cp .env.example .env
docker compose up --build
```
- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000/docs`
- Mailpit Inbox: `http://localhost:8025`

---

## 6. Seed Credentials

| Role | Email | Password |
| :--- | :--- | :--- |
| **Administrator** | `admin@haverkie.ai` | `Admin@123456` |
| **Sales Engineer** | `sales@haverkie.ai` | `Sales@123456` |

*Note: Quick-fill buttons are provided on the login page for one-click access.*

---

## 7. Automated End-to-End Demo Scenario

To execute the complete 13-step industrial demo scenario (uploading a real sample PDF, extracting 10 cylinders, 5 valves, 2 sensors, matching catalogue products, pricing, approving, generating certified PDF, and sending to Mailpit):

```bash
PYTHONPATH=backend backend/venv/bin/python run_demo_scenario.py
```

### Demonstration Steps Performed:
1. **Authentication**: Signs in as Admin user.
2. **Ingestion**: Ingests `backend/sample_files/sample_industrial_rfq.pdf`.
3. **Extraction**: Extracts 10 pneumatic cylinders, 5 solenoid valves, 2 pressure transmitters.
4. **Missing Info Check**: Flags any missing operating pressures or delivery parameters.
5. **Catalogue Match**: Matches products to catalogue (`CYL-PNE-50-100-DA`, `VLV-SOL-52-24V`, `SNS-PRS-0-10BAR`).
6. **Pricing Calculation**: Deterministic Decimal math with Indian GST (CGST/SGST 18% or IGST).
7. **Approval**: Submits and approves commercial terms.
8. **PDF Generation**: Renders branded PDF quotation to `storage/quotations/`.
9. **Email Delivery**: Dispatches email with PDF attachment to Mailpit SMTP (`127.0.0.1:1025`).
10. **Follow-up**: Schedules automated client follow-up reminder.

---

## 8. Automated Testing

### Backend Tests (Pytest)
```bash
PYTHONPATH=backend backend/venv/bin/pytest backend/tests -v
```
Verifies:
- Authentication & JWT token security
- Organization data isolation
- Decimal pricing & Indian GST calculations (CGST/SGST vs IGST)
- Document parsing & Gemini schema validation
- Complete quotation approval & revision audit trails

### Frontend Tests (Vitest)
```bash
cd frontend && npm test
```
Verifies:
- Currency and decimal financial formatting
- UI component state logic

---

## 9. Documentation of Limitations

1. **OCR on Scanned Documents**: Offline execution uses embedded PyMuPDF vector text extraction. Real image OCR activates when `GEMINI_API_KEY` is provided.
2. **Local SMTP**: Outbound emails route to Mailpit by default to prevent accidental client dispatch during testing. For production, set `ENABLE_REAL_EMAIL_DELIVERY=true` and provide SMTP credentials in `.env`.
3. **Multi-tenancy**: Multi-tenancy is organization-scoped. All records (customers, quotations, products, logs) are partitioned by `organization_id`.
