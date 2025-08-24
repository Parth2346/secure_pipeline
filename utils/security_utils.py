from fastapi import UploadFile
import os

class SecurityValidator:
    """Validates uploaded files for security compliance"""

    async def validate_file(self, file: UploadFile) -> dict:
        allowed_extensions = [".csv", ".json"]
        filename = file.filename.lower()

        if not any(filename.endswith(ext) for ext in allowed_extensions):
            return {"valid": False, "error": "Invalid file type"}

        if file.size > 5 * 1024 * 1024:  # 5 MB limit
            return {"valid": False, "error": "File too large"}

        return {"valid": True}
