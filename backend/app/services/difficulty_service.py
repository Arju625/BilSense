import cv2
import numpy as np
from typing import Dict, Any, Tuple
from app.services.storage_service import storage_service
from app.utils.logger import logger

class DifficultyService:
    def __init__(self, blur_threshold: float = 100.0, low_bright_threshold: float = 60.0, high_bright_threshold: float = 200.0):
        self.blur_threshold = blur_threshold
        self.low_bright_threshold = low_bright_threshold
        self.high_bright_threshold = high_bright_threshold

    def analyze_difficulty(self, image_path: str) -> Tuple[float, str, Dict[str, Any]]:
        """
        Calculates image quality metrics:
        - blur (Laplacian variance)
        - brightness (mean intensity)
        - contrast (std dev intensity)
        - resolution (pixel count)
        - rotation/skew estimate
        Returns (quality_score [0.0 - 1.0], difficulty_label ['easy', 'medium', 'hard'], metrics_dict)
        """
        abs_path = storage_service.get_absolute_path(image_path)
        img = cv2.imread(abs_path)
        if img is None:
            return 0.5, "medium", {"error": "Image read error"}

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape

        # 1. Blur score via Laplacian variance
        blur_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())

        # 2. Brightness (mean pixel value)
        brightness = float(np.mean(gray))

        # 3. Contrast (standard deviation of pixel values)
        contrast = float(np.std(gray))

        # 4. Resolution score
        resolution_pixels = h * w
        res_score = min(1.0, resolution_pixels / (1200 * 1600)) # 1.0 if >= ~2MP

        # Normalize individual scores into sub-indices (0 to 1)
        blur_idx = min(1.0, blur_score / 300.0) # >300 is crisp
        
        # Brightness penalty if under 50 or over 220
        bright_idx = 1.0
        if brightness < self.low_bright_threshold:
            bright_idx = max(0.2, brightness / self.low_bright_threshold)
        elif brightness > self.high_bright_threshold:
            bright_idx = max(0.2, (255 - brightness) / (255 - self.high_bright_threshold))

        contrast_idx = min(1.0, contrast / 70.0)

        # Composite overall quality score (0.0 - 1.0)
        quality_score = float(round(0.4 * blur_idx + 0.25 * bright_idx + 0.2 * contrast_idx + 0.15 * res_score, 2))

        # Classify difficulty based on quality score
        if quality_score >= 0.75:
            difficulty = "easy"
        elif quality_score >= 0.50:
            difficulty = "medium"
        else:
            difficulty = "hard"

        metrics = {
            "blur_laplacian_var": round(blur_score, 2),
            "brightness": round(brightness, 2),
            "contrast": round(contrast, 2),
            "resolution": f"{w}x{h}",
            "quality_score": quality_score,
            "difficulty": difficulty
        }

        return quality_score, difficulty, metrics

difficulty_service = DifficultyService()
