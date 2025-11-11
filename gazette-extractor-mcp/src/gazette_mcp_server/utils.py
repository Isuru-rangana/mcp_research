"""Utility functions for gazette-mcp-server."""

import os
import logging
from pathlib import Path
from typing import Dict, Any, Optional

from .config import settings
from .exceptions import ValidationError, FileNotFoundError, FileSizeError


logger = logging.getLogger(__name__)


def validate_pdf_path(pdf_path: str) -> Path:
    """Validate and return absolute PDF path.
    
    Args:
        pdf_path: Path to PDF file
    
    Returns:
        Absolute Path object
    
    Raises:
        ValidationError: If path is invalid
        FileNotFoundError: If file doesn't exist
    """
    if not pdf_path:
        raise ValidationError("PDF path cannot be empty")
    
    path = settings.get_absolute_path(pdf_path)
    
    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {path}")
    
    if not path.is_file():
        raise ValidationError(f"Path is not a file: {path}")
    
    if path.suffix.lower() != '.pdf':
        raise ValidationError(f"File must be a PDF: {path}")
    
    return path


def check_file_size(pdf_path: Path) -> None:
    """Check if file size is within limits.
    
    Args:
        pdf_path: Path to PDF file
    
    Raises:
        FileSizeError: If file is too large
    """
    file_size_mb = pdf_path.stat().st_size / (1024 * 1024)
    
    if file_size_mb > settings.max_file_size_mb:
        raise FileSizeError(
            f"File size {file_size_mb:.1f}MB exceeds limit of {settings.max_file_size_mb}MB"
        )


def ensure_output_directory(output_path: Optional[str] = None) -> Path:
    """Ensure output directory exists.
    
    Args:
        output_path: Optional output directory path
    
    Returns:
        Path to output directory
    """
    output_dir = Path(output_path or settings.default_output_path)
    
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        return output_dir
    except Exception as e:
        logger.error(f"Failed to create output directory: {e}")
        raise ValidationError(f"Cannot create output directory: {e}")


def format_extraction_result(
    success: bool,
    data: Dict[str, Any],
    extraction_type: str,
    message: str = "",
    error: Optional[str] = None
) -> Dict[str, Any]:
    """Format extraction result consistently.
    
    Args:
        success: Whether extraction was successful
        data: Extracted data
        extraction_type: Type of extraction performed
        message: Success message
        error: Error message if any
    
    Returns:
        Formatted result dictionary
    """
    result = {
        "success": success,
        "extraction_type": extraction_type,
        "timestamp": logging.Formatter().formatTime(logging.LogRecord(
            name="", level=0, pathname="", lineno=0, msg="", args=(), exc_info=None
        )),
    }
    
    if success:
        result.update({
            "data": data,
            "message": message or f"Successfully extracted {extraction_type} data"
        })
    else:
        result.update({
            "error": error or "Extraction failed",
            "data": {}
        })
    
    return result


def get_file_info(pdf_path: str) -> Dict[str, Any]:
    """Get file information for logging/debugging.
    
    Args:
        pdf_path: Path to PDF file
    
    Returns:
        Dictionary with file information
    """
    try:
        path = Path(pdf_path)
        stat = path.stat()
        
        return {
            "path": str(path.absolute()),
            "size_bytes": stat.st_size,
            "size_mb": round(stat.st_size / (1024 * 1024), 2),
            "modified": stat.st_mtime,
            "exists": path.exists(),
            "is_file": path.is_file()
        }
    except Exception as e:
        logger.error(f"Failed to get file info: {e}")
        return {"error": str(e)}
