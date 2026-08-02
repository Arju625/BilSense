import os
import shutil
from typing import Tuple
from app.core.config import settings
from app.utils.logger import logger

class StorageService:
    def __init__(self, base_dir: str = None):
        self.base_dir = base_dir or settings.UPLOAD_DIR
        os.makedirs(self.base_dir, exist_ok=True)
        os.makedirs(os.path.join(self.base_dir, "original"), exist_ok=True)
        os.makedirs(os.path.join(self.base_dir, "preprocessed"), exist_ok=True)

    def save_uploaded_file(self, file_content: bytes, filename: str) -> Tuple[str, str]:
        """
        Saves original uploaded file to storage.
        Returns (relative_path, absolute_path).
        """
        target_path = os.path.join(self.base_dir, "original", filename)
        with open(target_path, "wb") as f:
            f.write(file_content)
        rel_path = os.path.join("uploads", "original", filename)
        return rel_path, target_path

    def save_preprocessed_file(self, image_bytes: bytes, filename: str) -> Tuple[str, str]:
        """
        Saves preprocessed file to storage.
        Returns (relative_path, absolute_path).
        """
        target_path = os.path.join(self.base_dir, "preprocessed", filename)
        with open(target_path, "wb") as f:
            f.write(image_bytes)
        rel_path = os.path.join("uploads", "preprocessed", filename)
        return rel_path, target_path

    def get_absolute_path(self, relative_path: str) -> str:
        if os.path.isabs(relative_path):
            return relative_path
        clean_rel = relative_path.replace("uploads/", "").replace("uploads\\", "")
        return os.path.abspath(os.path.join(self.base_dir, clean_rel))

storage_service = StorageService()
