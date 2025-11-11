"""Custom exceptions for gazette-mcp-server."""


class GazetteMCPError(Exception):
    """Base exception for gazette-mcp-server."""
    pass


class ExtractionError(GazetteMCPError):
    """Raised when extraction fails."""
    pass


class ValidationError(GazetteMCPError):
    """Raised when input validation fails."""
    pass


class ConfigurationError(GazetteMCPError):
    """Raised when configuration is invalid."""
    pass


class FileNotFoundError(GazetteMCPError):
    """Raised when a required file is not found."""
    pass


class FileSizeError(GazetteMCPError):
    """Raised when file size exceeds limits."""
    pass
