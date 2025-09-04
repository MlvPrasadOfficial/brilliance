from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import os
import aiofiles
from pathlib import Path
from typing import Dict, Any
import hashlib
from datetime import datetime

from core.config import settings

router = APIRouter()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)) -> Dict[str, Any]:
    """Handle file upload"""
    
    try:
        # Validate file extension
        file_extension = Path(file.filename).suffix.lower()
        if file_extension not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_extension} not allowed. Allowed types: {settings.ALLOWED_EXTENSIONS}"
            )
        
        # Validate file size
        contents = await file.read()
        file_size = len(contents)
        
        if file_size > settings.MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE / 1024 / 1024}MB"
            )
        
        # Generate unique filename
        file_hash = hashlib.md5(contents).hexdigest()[:8]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_filename = f"{timestamp}_{file_hash}{file_extension}"
        file_path = UPLOAD_DIR / safe_filename
        
        # Save file
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(contents)
        
        # Return file info
        return {
            "success": True,
            "file_info": {
                "original_name": file.filename,
                "saved_name": safe_filename,
                "file_path": str(file_path),
                "size": file_size,
                "extension": file_extension,
                "upload_time": datetime.now().isoformat()
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/upload/status")
async def get_upload_status() -> Dict[str, Any]:
    """Get upload service status"""
    
    uploaded_files = list(UPLOAD_DIR.glob("*"))
    total_size = sum(f.stat().st_size for f in uploaded_files if f.is_file())
    
    return {
        "status": "online",
        "upload_directory": str(UPLOAD_DIR),
        "total_files": len(uploaded_files),
        "total_size_mb": round(total_size / 1024 / 1024, 2),
        "allowed_extensions": settings.ALLOWED_EXTENSIONS,
        "max_file_size_mb": settings.MAX_UPLOAD_SIZE / 1024 / 1024
    }


@router.delete("/upload/{filename}")
async def delete_uploaded_file(filename: str) -> Dict[str, Any]:
    """Delete an uploaded file"""
    
    file_path = UPLOAD_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    try:
        os.remove(file_path)
        return {
            "success": True,
            "message": f"File {filename} deleted successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))