# BillSense AI API Specification

## Endpoints

### Receipts
- `POST /api/receipts/upload`: Upload image file (`multipart/form-data`)
- `GET /api/receipts`: List all receipts with pagination & status filters
- `GET /api/receipts/{id}`: Detailed receipt view including extraction, predictions & Zoho status

### Extraction & Processing
- `POST /api/receipts/{id}/preprocess`: Run OpenCV image enhancement & quality analysis
- `POST /api/receipts/{id}/extract`: Run multi-model vision extraction, consensus & validation
- `GET /api/receipts/{id}/result`: Fetch consolidated extraction result

### Human Review
- `PUT /api/receipts/{id}/review`: Submit human edits, approve or reject receipt

### Zoho Books Integration
- `GET /api/zoho/connect`: OAuth authorization URL
- `GET /api/zoho/callback`: OAuth callback handler
- `POST /api/receipts/{id}/zoho-sync`: Create Expense or Bill in Zoho Books

### Analytics & Evaluation
- `GET /api/analytics`: Aggregate statistics and performance summary
- `GET /api/evaluation/results`: Benchmark metrics comparison across Gemini, OpenAI & Claude
