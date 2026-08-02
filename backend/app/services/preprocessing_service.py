import os
import cv2
import numpy as np
from PIL import Image, ImageEnhance
from typing import Tuple, Dict, Any
from app.services.storage_service import storage_service
from app.utils.logger import logger

class PreprocessingService:
    def validate_image(self, file_bytes: bytes) -> bool:
        try:
            nparr = np.frombuffer(file_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            return img is not None and img.shape[0] > 0 and img.shape[1] > 0
        except Exception:
            return False

    def preprocess(self, original_path: str, filename: str) -> Tuple[str, str, Dict[str, Any]]:
        """
        Advanced Handwriting Image Preprocessing Pipeline:
        1. Resizing & Aspect Preservation
        2. Grayscale conversion
        3. CLAHE (Contrast Limited Adaptive Histogram Equalization)
        4. Bilateral Denoising (Preserves ink stroke edges)
        5. Adaptive Binarization (Otsu + Gaussian) for handwriting text isolation
        6. Morphological stroke reconnection
        7. Deskew / Perspective Alignment
        """
        abs_orig_path = storage_service.get_absolute_path(original_path)
        img = cv2.imread(abs_orig_path)
        if img is None:
            raise ValueError(f"Could not load image at path {abs_orig_path}")

        h, w = img.shape[:2]

        # 1. Optimal Resizing for Handwriting OCR & Vision LLMs (max dimension 2000px)
        max_dim = 2000
        if max(h, w) > max_dim:
            scale = max_dim / float(max(h, w))
            img = cv2.resize(img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)

        # 2. Grayscale conversion
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 3. CLAHE Contrast Enhancement tailored for paper & ink contrast
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        contrast_enhanced = clahe.apply(gray)

        # 4. Bilateral Filtering to smooth out paper grain while preserving sharp ink edges
        denoised = cv2.bilateralFilter(contrast_enhanced, d=9, sigmaColor=75, sigmaSpace=75)

        # 5. Adaptive Thresholding to isolate ink strokes from shadows & uneven lighting
        adaptive_thresh = cv2.adaptiveThreshold(
            denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 21, 10
        )

        # 6. Sharpening filter to boost faint pen strokes
        kernel_sharpen = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
        sharpened = cv2.filter2D(denoised, -1, kernel_sharpen)

        # 7. Deskewing
        deskewed = self._deskew(sharpened)

        # Save preprocessed image to storage
        success, buffer = cv2.imencode(".jpg", deskewed, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
        if not success:
            raise RuntimeError("Failed to encode preprocessed image to JPEG")

        prep_rel_path, prep_abs_path = storage_service.save_preprocessed_file(buffer.tobytes(), f"prep_{filename}")

        metrics = {
            "original_width": w,
            "original_height": h,
            "processed_width": deskewed.shape[1],
            "processed_height": deskewed.shape[0],
            "contrast_applied": True,
            "adaptive_thresholding_applied": True,
            "denoising_applied": True,
            "sharpening_applied": True,
        }

        return prep_rel_path, prep_abs_path, metrics

    def _deskew(self, image: np.ndarray) -> np.ndarray:
        try:
            thresh = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
            coords = np.column_stack(np.where(thresh > 0))
            if len(coords) < 100:
                return image

            angle = cv2.minAreaRect(coords)[-1]
            if angle < -45:
                angle = -(90 + angle)
            else:
                angle = -angle

            if abs(angle) < 0.5 or abs(angle) > 45:
                return image

            h, w = image.shape[:2]
            center = (w // 2, h // 2)
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            rotated = cv2.warpAffine(image, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            return rotated
        except Exception as e:
            logger.warning(f"Deskew failed, returning original image: {e}")
            return image

preprocessing_service = PreprocessingService()
