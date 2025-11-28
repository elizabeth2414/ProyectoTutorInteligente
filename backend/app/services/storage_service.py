# backend/app/services/storage_service.py

import os
from pathlib import Path

class StorageService:
    def __init__(self, base_dir: str = "./uploads"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def save_file(self, filename: str, content: bytes) -> str:
        file_path = self.base_dir / filename
        with open(file_path, "wb") as f:
            f.write(content)
        return str(file_path)

    def get_file(self, filename: str) -> str:
        file_path = self.base_dir / filename
        if file_path.exists():
            return str(file_path)
        raise FileNotFoundError(f"Archivo {filename} no encontrado")

# Instancia global
storage_service = StorageService()
