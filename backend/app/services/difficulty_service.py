import cv2
import numpy as np
from typing import Dict, Any, Tuple
from app.services.storage_service import storage_service
from app.utils.logger import logger

class DifficultyService:
    def analyze_difficulty(self, image_path: str) -> Tuple[float, str, Dict[str, Any]]:
        """
        Calculates smart image quality analysis metrics:
        - resolution_score
        - blur_score
        - brightness_score
        - contrast_score
        - noise_score
        - overall_quality
        Classifies image into: ['excellent', 'good', 'acceptable', 'poor', 'unusable']
        """
        abs_path = storage_service.get_absolute_path(image_path)
        img = cv2.imread(abs_path)
        if img is None:
            return 0.0, "unusable", {
                "resolution_score": 0.0,
                "blur_score": 0.0,
                "brightness_score": 0.0,
                "contrast_score": 0.0,
                "noise_score": 0.0,
                "overall_quality": 0.0,
                "classification": "unusable",
                "is_usable": False,
                "error": "Image read failure"
            }

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape

        # 1. Resolution score (target 1080p / 2MP+)
        res_pixels = h * w
        resolution_score = min(1.0, round(res_pixels / (1200.0 * 1600.0), 3))

        # 2. Blur score (Laplacian variance)
        lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        blur_score = min(1.0, round(lap_var / 250.0, 3))

        # 3. Brightness score (mean pixel intensity)
        mean_bright = float(np.mean(gray))
        if mean_bright < 50:
            brightness_score = round(max(0.1, mean_bright / 50.0), 3)
        elif mean_bright > 220:
            brightness_score = round(max(0.1, (255.0 - mean_bright) / 35.0), 3)
        else:
            brightness_score = 1.0

        # 4. Contrast score (std dev of pixel intensity)
        std_contrast = float(np.std(gray))
        contrast_score = min(1.0, round(std_contrast / 65.0, 3))

        # 5. Noise score (high-frequency noise estimate via median difference)
        blurred = cv2.medianBlur(gray, 3)
        noise_var = float(np.mean(np.abs(gray.astype(np.float32) - blurred.astype(np.float32))))
        noise_score = max(0.1, round(1.0 - (noise_var / 25.0), 3))

        # 6. Overall Quality Score
        overall_quality = round(
            0.30 * blur_score +
            0.25 * contrast_score +
            0.20 * brightness_score +
            0.15 * resolution_score +
            0.10 * noise_score,
            3
        )

        # 7. Classification
        if res_pixels < (150 * 150) or overall_quality < 0.20:
            classification = "unusable"
            difficulty = "hard"
            is_usable = False
        elif overall_quality >= 0.85:
            classification = "excellent"
            difficulty = "easy"
            is_usable = True
        elif overall_quality >= 0.70:
            classification = "good"
            difficulty = "easy"
            is_usable = True
        elif overall_quality >= 0.50:
            classification = "acceptable"
            difficulty = "medium"
            is_usable = True
        else:
            classification = "poor"
            difficulty = "hard"
            is_usable = True

        metrics = {
            "resolution_score": resolution_score,
            "blur_score": blur_score,
            "brightness_score": brightness_score,
            "contrast_score": contrast_score,
            "noise_score": noise_score,
            "overall_quality": overall_quality,
            "classification": classification,
            "difficulty": difficulty,
            "is_usable": is_usable,
            "image_dimensions": f"{w}x{h}",
            "laplacian_var": round(lap_var, 2)
        }

        return overall_quality, difficulty, metrics

difficulty_service = DifficultyService()
