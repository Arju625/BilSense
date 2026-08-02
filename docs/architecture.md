# BillSense AI System Architecture

## Main Pipeline Flow
1. **User Interface**: Drag-and-drop receipt image upload in React + Vite dashboard.
2. **Preprocessing**: OpenCV CLAHE contrast enhancement, grayscale conversion, bilateral noise filter, sharpening, deskewing.
3. **Quality & Difficulty Classifier**: Image quality metrics (Laplacian variance blur, mean brightness, contrast, resolution) classify receipts into `easy`, `medium`, or `hard`.
4. **Multi-Vision LLM Extraction**: Parallel API queries to Google Gemini 2.5 Flash, OpenAI GPT-4o, and Anthropic Claude 3.5 Sonnet using standardized 12-field financial schema.
5. **Output Normalization**: Standardizing Indian monetary values (₹, Rs, INR, /-) to float, dates (DD/MM/YYYY, DD-MM-YYYY) to ISO YYYY-MM-DD, and string cleaning.
6. **Field-Level Consensus Engine**: Independent voting across models for every individual field with configurable numeric tolerance.
7. **Weighted Confidence Scoring**:
   - Model Agreement: 40%
   - Image Quality: 20%
   - Format Validity: 15%
   - Arithmetic Validation: 15%
   - Cross-field Consistency: 10%
8. **Financial Validation**:
   - `sum(items.amount) ≈ subtotal`
   - `subtotal - discount + CGST + SGST + IGST ≈ total`
   - `quantity * unit_price ≈ amount`
   - Date range sanity & 15-character Indian GSTIN format check.
9. **Human Review / Approval**: Auto-approves if confidence >= 0.85 and validation passes; routes to human review otherwise. Records all edits in audit logs.
10. **Zoho Books Sync**: Creates Expenses or Bills via OAuth 2.0 API.
