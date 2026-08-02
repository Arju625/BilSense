# BillSense AI

**AI-Based Handwritten Indian Receipt Understanding and Automated Accounting System**

BillSense AI is a full-stack AI web application and experimental benchmarking platform that extracts structured financial data from handwritten Indian bills and receipts using three vision LLMs:
1. **Google Gemini 2.5 Flash**
2. **OpenAI GPT-4o**
3. **Anthropic Claude 3.5 Sonnet**

The system compares model outputs, performs field-level consensus voting, validates arithmetic & GST compliance, routes low-confidence fields for human review, and synchronizes accounting data with **Zoho Books**.

---

## Workspace Location & Recommendation

Project directory: `C:\Users\HP\.gemini\antigravity\scratch\billsense-ai`

> **Note**: It is recommended to set `C:\Users\HP\.gemini\antigravity\scratch\billsense-ai` as your active workspace root.

---

## Features

- **OpenCV Preprocessing Pipeline**: Contrast enhancement (CLAHE), noise reduction, sharpening, deskewing.
- **Image Quality & Difficulty Classifier**: Automatic blur (Laplacian variance), brightness, contrast, and resolution metric analysis into `easy`, `medium`, and `hard`.
- **Field-Level Consensus Engine**: Independent voting per field across Gemini, OpenAI, and Claude with numeric tolerance.
- **Weighted Confidence System**: Agreement (40%), Quality (20%), Format (15%), Arithmetic (15%), Cross-field (10%).
- **Financial & GST Validation**: Line item sum verification, tax calculation check, Indian GSTIN 15-char format validation.
- **Human Review Interface**: Side-by-side receipt image & editable field panel with full audit trail logging.
- **Zoho Books Integration**: OAuth 2.0 automatic expense & bill creation.
- **Benchmarking & Analytics**: Real-time Recharts dashboards comparing model accuracy, latency, and costs.

---

## Quick Start (Running Locally)

### Prerequisites
- Python 3.10+
- Node.js 18+ & npm

### 1. Backend Setup

```bash
cd backend
python -m venv venv
# On Windows:
venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env

# Run database migrations
alembic upgrade head

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```

Backend will start at: `http://localhost:8000` (API Docs at `http://localhost:8000/docs`).

### 2. Frontend Setup

In a separate terminal window:

```bash
cd frontend
npm install
npm run dev
```

Frontend will start at: `http://localhost:5173`

---

## Running with Docker Compose

```bash
docker-compose up --build
```

- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000`
- PostgreSQL: `localhost:5432`

---

## Running Evaluation & Benchmarking Framework

```bash
cd evaluation
python run_evaluation.py
```

Results are exported to `evaluation/results/benchmark_summary.csv`.

---

## Environment Variables Configuration

Copy `.env.example` to `.env` in the `backend/` directory:

```env
DATABASE_URL=sqlite:///./billsense.db

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash

OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4o

ANTHROPIC_API_KEY=your_anthropic_api_key
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022

ZOHO_CLIENT_ID=your_zoho_client_id
ZOHO_CLIENT_SECRET=your_zoho_client_secret
ZOHO_REDIRECT_URI=http://localhost:8000/api/zoho/callback
ZOHO_ORGANIZATION_ID=your_zoho_org_id
```

*Note: If API keys are left blank, BillSense AI provides intelligent fallback mock extractions so the entire application and UI remain 100% functional out-of-the-box.*

---

## Testing

```bash
cd backend
pytest
```
