# BillSense AI Evaluation & Benchmarking Methodology

## Benchmarking Metrics
1. **Field Accuracy**: Percentage of correct leaf fields.
2. **Exact Match Accuracy**: Percentage of receipts where all 12 fields are 100% accurate.
3. **Character Error Rate (CER)**: Levenshtein distance on text strings divided by string length.
4. **Numeric Accuracy**: Precision of monetary values within ±1.0 INR tolerance.
5. **Item Extraction Accuracy**: Matching line item names, quantities, unit prices & line amounts.
6. **GSTIN Accuracy**: Format and character accuracy of vendor 15-digit GSTIN.
7. **Total Amount Accuracy**: Correct extraction of grand total.
8. **JSON Validity**: Rate of valid JSON outputs parsed without syntax errors.
9. **Latency Metrics**: Mean, median, and P95 processing times.
10. **Cost Efficiency**: Cost per receipt and cost per 100% correctly extracted receipt.
11. **Human Review Rate**: Percentage of receipts routed for manual verification.

## Supported Experiments
- **Experiment 1**: Individual model comparison (Gemini vs OpenAI vs Claude).
- **Experiment 2**: Raw image vs OpenCV preprocessed image accuracy comparison.
- **Experiment 3**: Single model vs Field-Level Consensus Ensemble.
- **Experiment 4**: Cost-aware model routing strategy.
