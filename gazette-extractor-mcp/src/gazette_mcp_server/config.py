"""Configuration management for gazette-mcp-server."""

import os
from pathlib import Path
from typing import Optional

from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # OpenAI Configuration
    openai_api_key: Optional[str] = Field(
        default=None,
        description="OpenAI API key for gztextractor",
        env="OPENAI_API_KEY"
    )
    
    # Server Configuration
    server_name: str = Field(
        default="gazette-extractor",
        description="MCP server name"
    )
    server_version: str = Field(
        default="0.1.0",
        description="MCP server version"
    )
    
    # Extraction Configuration
    default_output_path: str = Field(
        default="./output",
        description="Default output directory for extracted data"
    )
    max_file_size_mb: int = Field(
        default=50,
        description="Maximum PDF file size in MB"
    )
    
    # Logging Configuration
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()


def validate_environment() -> bool:
    """Validate that required environment variables are set.
    
    Returns:
        True if environment is valid, False otherwise
    """
    if not settings.openai_api_key:
        return False
    
    # Check if default output directory exists or can be created
    output_path = Path(settings.default_output_path)
    try:
        output_path.mkdir(parents=True, exist_ok=True)
        return True
    except Exception:
        return False


def get_absolute_path(file_path: str) -> Path:
    """Convert relative path to absolute path.
    
    Args:
        file_path: File path to convert
    
    Returns:
        Absolute Path object
    """
    return Path(file_path).expanduser().resolve()


def check_file_size(file_path: str, max_size_mb: int = None) -> bool:
    """Check if file size is within limits.
    
    Args:
        file_path: Path to the file
        max_size_mb: Maximum allowed size in MB (uses settings if None)
    
    Returns:
        True if file size is acceptable
    """
    max_size = max_size_mb or settings.max_file_size_mb
    file_path_obj = Path(file_path)
    
    if not file_path_obj.exists():
        return False
    
    file_size_mb = file_path_obj.stat().st_size / (1024 * 1024)
    return file_size_mb <= max_size
