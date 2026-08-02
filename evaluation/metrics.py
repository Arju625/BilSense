import numpy as np
from typing import Tuple

def calculate_cer(predicted: str, ground_truth: str) -> float:
    """
    Calculates Character Error Rate (CER) via Levenshtein edit distance.
    """
    if not ground_truth and not predicted:
        return 0.0
    if not ground_truth or not predicted:
        return 1.0

    p, g = str(predicted).lower(), str(ground_truth).lower()
    dp = np.zeros((len(g) + 1, len(p) + 1), dtype=int)

    for i in range(len(g) + 1):
        dp[i][0] = i
    for j in range(len(p) + 1):
        dp[0][j] = j

    for i in range(1, len(g) + 1):
        for j in range(1, len(p) + 1):
            cost = 0 if g[i - 1] == p[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,       # Deletion
                dp[i][j - 1] + 1,       # Insertion
                dp[i - 1][j - 1] + cost # Substitution
            )

    return float(dp[len(g)][len(p)]) / max(1, len(g))

def calculate_field_accuracy(pred_dict: dict, gt_dict: dict) -> float:
    matches = 0
    total = 0

    def traverse(p, g):
        nonlocal matches, total
        if isinstance(g, dict) and isinstance(p, dict):
            for k in g:
                traverse(p.get(k), g.get(k))
        elif isinstance(g, list) and isinstance(p, list):
            for i in range(len(g)):
                p_item = p[i] if i < len(p) else None
                traverse(p_item, g[i])
        else:
            total += 1
            if p == g or (isinstance(p, (int, float)) and isinstance(g, (int, float)) and abs(p - g) <= 1.0):
                matches += 1

    traverse(pred_dict, gt_dict)
    return (matches / total) if total > 0 else 1.0

def calculate_precision_recall_f1(pred_dict: dict, gt_dict: dict) -> Tuple[float, float, float]:
    tp = 0
    fp = 0
    fn = 0

    def traverse(p, g):
        nonlocal tp, fp, fn
        if isinstance(g, dict) and isinstance(p, dict):
            for k in g:
                traverse(p.get(k), g.get(k))
        elif isinstance(g, list) and isinstance(p, list):
            for i in range(len(g)):
                p_item = p[i] if i < len(p) else None
                traverse(p_item, g[i])
        else:
            if g is not None and p is not None:
                if p == g or (isinstance(p, (int, float)) and isinstance(g, (int, float)) and abs(p - g) <= 1.0):
                    tp += 1
                else:
                    fp += 1
                    fn += 1
            elif g is not None and p is None:
                fn += 1
            elif g is None and p is not None:
                fp += 1

    traverse(pred_dict, gt_dict)
    precision = tp / max(1, tp + fp)
    recall = tp / max(1, tp + fn)
    f1 = (2 * precision * recall) / max(1e-6, precision + recall)
    return round(precision, 4), round(recall, 4), round(f1, 4)
