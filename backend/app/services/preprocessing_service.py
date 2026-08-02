import os
import cv2
import numpy as np
from PIL import Image
from typing import Tuple, Dict, Any, List, Optional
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
        Advanced Multi-stage Preprocessing & Perspective Alignment Pipeline.
        Generates multi-view variants (enhanced, grayscale, threshold, upscaled)
        and attempts 4-corner perspective correction for angled bill photographs.
        """
        abs_orig_path = storage_service.get_absolute_path(original_path)
        img = cv2.imread(abs_orig_path)
        if img is None:
            raise ValueError(f"Could not load image at path {abs_orig_path}")

        h, w = img.shape[:2]

        # 1. Perspective Correction for Angled Photograph Bills
        warped_img, perspective_applied = self._correct_perspective(img)

        # 2. Resizing & Aspect Ratio Scaling (max 2000px)
        max_dim = 2000
        cur_h, cur_w = warped_img.shape[:2]
        if max(cur_h, cur_w) > max_dim:
            scale = max_dim / float(max(cur_h, cur_w))
            processed_base = cv2.resize(warped_img, (int(cur_w * scale), int(cur_h * scale)), interpolation=cv2.INTER_AREA)
        else:
            processed_base = warped_img

        # 3. Grayscale conversion
        gray = cv2.cvtColor(processed_base, cv2.COLOR_BGR2GRAY)

        # 4. CLAHE Contrast Enhancement
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        contrast_enhanced = clahe.apply(gray)

        # 5. Bilateral Filtering (preserves ink stroke edges)
        denoised = cv2.bilateralFilter(contrast_enhanced, d=9, sigmaColor=75, sigmaSpace=75)

        # 6. Sharpening filter
        kernel_sharpen = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
        sharpened = cv2.filter2D(denoised, -1, kernel_sharpen)

        # 7. Deskewing
        deskewed = self._deskew(sharpened)

        # 8. Multi-View Variants Generation
        variants_dict = self._generate_variants(processed_base, gray, deskewed, filename)

        # Save main preprocessed image to storage
        success, buffer = cv2.imencode(".jpg", deskewed, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
        if not success:
            raise RuntimeError("Failed to encode preprocessed image to JPEG")

        prep_rel_path, prep_abs_path = storage_service.save_preprocessed_file(buffer.tobytes(), f"prep_{filename}")

        metrics = {
            "original_width": w,
            "original_height": h,
            "processed_width": deskewed.shape[1],
            "processed_height": deskewed.shape[0],
            "perspective_corrected": perspective_applied,
            "contrast_applied": True,
            "adaptive_thresholding_applied": True,
            "denoising_applied": True,
            "sharpening_applied": True,
            "variants": variants_dict
        }

        return prep_rel_path, prep_abs_path, metrics

    def crop_region(self, image_path: str, region_type: str) -> Optional[str]:
        """
        Crops targeted regions of a receipt for second-pass verification.
        - 'header': Top 35% (Vendor, GSTIN, Bill #, Date)
        - 'items': Middle 30%-80% (Line Item Table)
        - 'totals': Bottom 40% (Subtotal, Taxes, Grand Total)
        """
        try:
            abs_path = storage_service.get_absolute_path(image_path)
            img = cv2.imread(abs_path)
            if img is None:
                return None

            h, w = img.shape[:2]
            if region_type == "header":
                crop = img[0:int(h * 0.40), 0:w]
            elif region_type == "items":
                crop = img[int(h * 0.25):int(h * 0.82), 0:w]
            elif region_type == "totals":
                crop = img[int(h * 0.55):h, 0:w]
            else:
                crop = img

            filename_stem = os.path.splitext(os.path.basename(image_path))[0]
            crop_rel_dir = os.path.join("uploads", "crops")
            crop_abs_dir = storage_service.get_absolute_path(crop_rel_dir)
            os.makedirs(crop_abs_dir, exist_ok=True)

            crop_filename = f"{filename_stem}_{region_type}.jpg"
            crop_abs_path = os.path.join(crop_abs_dir, crop_filename)

            cv2.imwrite(crop_abs_path, crop, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
            return os.path.join(crop_rel_dir, crop_filename).replace("\\", "/")
        except Exception as e:
            logger.warning(f"Failed to crop region {region_type}: {e}")
            return None

    def _correct_perspective(self, image: np.ndarray) -> Tuple[np.ndarray, bool]:
        """
        Detects 4 outer corners of a photographed bill document and applies perspective warp transform.
        """
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            edged = cv2.Canny(blurred, 50, 200)

            contours, _ = cv2.findContours(edged, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if not contours:
                return image, False

            contours = sorted(contours, key=cv2.contourArea, reverse=True)[:5]
            doc_cnt = None

            for c in contours:
                peri = cv2.arcLength(c, True)
                approx = cv2.approxPolyDP(c, 0.02 * peri, True)
                if len(approx) == 4 and cv2.contourArea(c) > (image.shape[0] * image.shape[1] * 0.20):
                    doc_cnt = approx
                    break

            if doc_cnt is None:
                return image, False

            pts = doc_cnt.reshape(4, 2)
            rect = self._order_points(pts)

            (tl, tr, br, bl) = rect
            widthA = np.sqrt(((br[0] - bl[0]) ** 2) + ((br[1] - bl[1]) ** 2))
            widthB = np.sqrt(((tr[0] - tl[0]) ** 2) + ((tr[1] - tl[1]) ** 2))
            maxWidth = max(int(widthA), int(widthB))

            heightA = np.sqrt(((tr[0] - br[0]) ** 2) + ((tr[1] - br[1]) ** 2))
            heightB = np.sqrt(((tl[0] - bl[0]) ** 2) + ((tl[1] - bl[1]) ** 2))
            maxHeight = max(int(heightA), int(heightB))

            dst = np.array([
                [0, 0],
                [maxWidth - 1, 0],
                [maxWidth - 1, maxHeight - 1],
                [0, maxHeight - 1]
            ], dtype="float32")

            M = cv2.getPerspectiveTransform(rect, dst)
            warped = cv2.warpPerspective(image, M, (maxWidth, maxHeight))
            return warped, True
        except Exception as e:
            logger.warning(f"Perspective correction error: {e}")
            return image, False

    def _order_points(self, pts: np.ndarray) -> np.ndarray:
        rect = np.zeros((4, 2), dtype="float32")
        s = pts.sum(axis=1)
        rect[0] = pts[np.argmin(s)]
        rect[2] = pts[np.argmax(s)]

        diff = np.diff(pts, axis=1)
        rect[1] = pts[np.argmin(diff)]
        rect[3] = pts[np.argmax(diff)]
        return rect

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
            logger.warning(f"Deskew failed: {e}")
            return image

    def _generate_variants(self, base_img: np.ndarray, gray: np.ndarray, enhanced: np.ndarray, filename: str) -> Dict[str, str]:
        variant_paths = {}
        try:
            var_dir_rel = os.path.join("uploads", "variants")
            var_dir_abs = storage_service.get_absolute_path(var_dir_rel)
            os.makedirs(var_dir_abs, exist_ok=True)
            stem = os.path.splitext(filename)[0]

            # 1. Grayscale
            gray_path_abs = os.path.join(var_dir_abs, f"{stem}_gray.jpg")
            cv2.imwrite(gray_path_abs, gray)
            variant_paths["grayscale"] = os.path.join(var_dir_rel, f"{stem}_gray.jpg").replace("\\", "/")

            # 2. Enhanced (CLAHE + Bilateral)
            enh_path_abs = os.path.join(var_dir_abs, f"{stem}_enhanced.jpg")
            cv2.imwrite(enh_path_abs, enhanced)
            variant_paths["enhanced"] = os.path.join(var_dir_rel, f"{stem}_enhanced.jpg").replace("\\", "/")

            # 3. Adaptive Threshold (Binarized)
            thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 21, 10)
            thresh_path_abs = os.path.join(var_dir_abs, f"{stem}_thresh.jpg")
            cv2.imwrite(thresh_path_abs, thresh)
            variant_paths["threshold"] = os.path.join(var_dir_rel, f"{stem}_thresh.jpg").replace("\\", "/")

            # 4. Upscaled (1.5x bicubic)
            h, w = gray.shape[:2]
            upscaled = cv2.resize(gray, (int(w * 1.5), int(h * 1.5)), interpolation=cv2.INTER_CUBIC)
            upscale_path_abs = os.path.join(var_dir_abs, f"{stem}_upscaled.jpg")
            cv2.imwrite(upscale_path_abs, upscaled)
            variant_paths["upscaled"] = os.path.join(var_dir_rel, f"{stem}_upscaled.jpg").replace("\\", "/")

        except Exception as e:
            logger.warning(f"Generating image variants error: {e}")

        return variant_paths

preprocessing_service = PreprocessingService()
