"""Main MCP server implementation for gazette extraction."""

import os
import sys
import logging
from pathlib import Path
from typing import Any, Dict, Optional

from fastmcp import FastMCP
from pydantic import BaseModel, Field

try:
    from gztextractor.main import run_pipeline
    GZT_AVAILABLE = True
except ImportError:
    GZT_AVAILABLE = False
    logging.warning("gztextractor not available. Install with: pip install gztextractor")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastMCP server
mcp = FastMCP(
    "gazette-extractor",
    version="0.1.0"
)


class ExtractionRequest(BaseModel):
    """Request model for gazette extraction."""
    pdf_path: str = Field(..., description="Path to the gazette PDF file")
    output_path: Optional[str] = Field(None, description="Output directory path")


class ExtractionResponse(BaseModel):
    """Response model for gazette extraction."""
    success: bool
    data: Dict[str, Any]
    message: str
    extraction_type: str


async def _extract_ministry_initial(pdf_path: str, output_path: Optional[str] = None) -> Dict[str, Any]:
    """Extract initial ministry structures from a gazette PDF.
    
    Args:
        pdf_path: Path to the gazette PDF file
        output_path: Optional output directory path
    
    Returns:
        Dictionary containing extracted ministry data
    """
    if not GZT_AVAILABLE:
        return {
            "success": False,
            "error": "gztextractor not available. Please install it first."
        }
    
    try:
        if not os.path.exists(pdf_path):
            return {
                "success": False,
                "error": f"PDF file not found: {pdf_path}"
            }
        
        result = run_pipeline(
            gazette_type="ministry-initial",
            pdf_path=pdf_path,
            output_path=output_path or "./output"
        )
        
        return {
            "success": True,
            "data": result,
            "extraction_type": "ministry-initial",
            "message": "Successfully extracted ministry initial data"
        }
        
    except Exception as e:
        logger.error(f"Error extracting ministry initial data: {e}")
        return {
            "success": False,
            "error": str(e),
            "extraction_type": "ministry-initial"
        }


@mcp.tool()
async def extract_ministry_initial(pdf_path: str, output_path: Optional[str] = None) -> Dict[str, Any]:
    """Extract initial ministry structures from a gazette PDF.
    
    Args:
        pdf_path: Path to the gazette PDF file
        output_path: Optional output directory path
    
    Returns:
        Dictionary containing extracted ministry data
    """
    return await _extract_ministry_initial(pdf_path, output_path)


async def _extract_ministry_amendment(pdf_path: str, output_path: Optional[str] = None) -> Dict[str, Any]:
    """Extract ministry amendments (ADD/OMIT/RENUMBER) from a gazette PDF.
    
    Args:
        pdf_path: Path to the gazette PDF file
        output_path: Optional output directory path
    
    Returns:
        Dictionary containing extracted amendment data
    """
    if not GZT_AVAILABLE:
        return {
            "success": False,
            "error": "gztextractor not available. Please install it first."
        }
    
    try:
        if not os.path.exists(pdf_path):
            return {
                "success": False,
                "error": f"PDF file not found: {pdf_path}"
            }
        
        result = run_pipeline(
            gazette_type="ministry-amendment",
            pdf_path=pdf_path,
            output_path=output_path or "./output"
        )
        
        return {
            "success": True,
            "data": result,
            "extraction_type": "ministry-amendment",
            "message": "Successfully extracted ministry amendment data"
        }
        
    except Exception as e:
        logger.error(f"Error extracting ministry amendment data: {e}")
        return {
            "success": False,
            "error": str(e),
            "extraction_type": "ministry-amendment"
        }


@mcp.tool()
async def extract_ministry_amendment(pdf_path: str, output_path: Optional[str] = None) -> Dict[str, Any]:
    """Extract ministry amendments (ADD/OMIT/RENUMBER) from a gazette PDF.
    
    Args:
        pdf_path: Path to the gazette PDF file
        output_path: Optional output directory path
    
    Returns:
        Dictionary containing extracted amendment data
    """
    return await _extract_ministry_amendment(pdf_path, output_path)


async def _extract_ministry_amendment_table(pdf_path: str, output_path: Optional[str] = None) -> Dict[str, Any]:
    """Extract ministry amendment table data from a gazette PDF.
    
    Args:
        pdf_path: Path to the gazette PDF file
        output_path: Optional output directory path
    
    Returns:
        Dictionary containing extracted amendment table data
    """
    if not GZT_AVAILABLE:
        return {
            "success": False,
            "error": "gztextractor not available. Please install it first."
        }
    
    try:
        if not os.path.exists(pdf_path):
            return {
                "success": False,
                "error": f"PDF file not found: {pdf_path}"
            }
        
        result = run_pipeline(
            gazette_type="ministry-amendment-table",
            pdf_path=pdf_path,
            output_path=output_path or "./output"
        )
        
        return {
            "success": True,
            "data": result,
            "extraction_type": "ministry-amendment-table",
            "message": "Successfully extracted ministry amendment table data"
        }
        
    except Exception as e:
        logger.error(f"Error extracting ministry amendment table data: {e}")
        return {
            "success": False,
            "error": str(e),
            "extraction_type": "ministry-amendment-table"
        }


@mcp.tool()
async def extract_ministry_amendment_table(pdf_path: str, output_path: Optional[str] = None) -> Dict[str, Any]:
    """Extract ministry amendment table data from a gazette PDF.
    
    Args:
        pdf_path: Path to the gazette PDF file
        output_path: Optional output directory path
    
    Returns:
        Dictionary containing extracted amendment table data
    """
    return await _extract_ministry_amendment_table(pdf_path, output_path)


async def _extract_persons(pdf_path: str, output_path: Optional[str] = None) -> Dict[str, Any]:
    """Extract personnel appointments and changes from a gazette PDF.
    
    Args:
        pdf_path: Path to the gazette PDF file
        output_path: Optional output directory path
    
    Returns:
        Dictionary containing extracted personnel data
    """
    if not GZT_AVAILABLE:
        return {
            "success": False,
            "error": "gztextractor not available. Please install it first."
        }
    
    try:
        if not os.path.exists(pdf_path):
            return {
                "success": False,
                "error": f"PDF file not found: {pdf_path}"
            }
        
        result = run_pipeline(
            gazette_type="persons",
            pdf_path=pdf_path,
            output_path=output_path or "./output"
        )
        
        return {
            "success": True,
            "data": result,
            "extraction_type": "persons",
            "message": "Successfully extracted personnel data"
        }
        
    except Exception as e:
        logger.error(f"Error extracting personnel data: {e}")
        return {
            "success": False,
            "error": str(e),
            "extraction_type": "persons"
        }


@mcp.tool()
async def extract_persons(pdf_path: str, output_path: Optional[str] = None) -> Dict[str, Any]:
    """Extract personnel appointments and changes from a gazette PDF.
    
    Args:
        pdf_path: Path to the gazette PDF file
        output_path: Optional output directory path
    
    Returns:
        Dictionary containing extracted personnel data
    """
    return await _extract_persons(pdf_path, output_path)


async def _list_supported_types() -> Dict[str, Any]:
    """List all supported extraction types.
    
    Returns:
        Dictionary containing supported extraction types and descriptions
    """
    return {
        "success": True,
        "supported_types": [
            {
                "type": "ministry-initial",
                "description": "Extract initial ministry structures with subjects, departments, and laws"
            },
            {
                "type": "ministry-amendment",
                "description": "Process gazette amendments (ADD/OMIT/RENUMBER changes)"
            },
            {
                "type": "ministry-amendment-table",
                "description": "Extract combined ministry and amendment table data"
            },
            {
                "type": "persons",
                "description": "Extract personnel appointments and changes (ADD/TERMINATE/RENAME)"
            }
        ]
    }


@mcp.tool()
async def list_supported_types() -> Dict[str, Any]:
    """List all supported extraction types.
    
    Returns:
        Dictionary containing supported extraction types and descriptions
    """
    return await _list_supported_types()


async def _validate_pdf(pdf_path: str) -> Dict[str, Any]:
    """Validate if a PDF file exists and is accessible.
    
    Args:
        pdf_path: Path to the PDF file to validate
    
    Returns:
        Dictionary with validation result
    """
    try:
        path = Path(pdf_path)
        exists = path.exists()
        is_file = path.is_file() if exists else False
        size = path.stat().st_size if exists else 0
        
        return {
            "success": True,
            "valid": exists and is_file and size > 0,
            "exists": exists,
            "is_file": is_file,
            "size_bytes": size,
            "absolute_path": str(path.absolute())
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "valid": False
        }


@mcp.tool()
async def validate_pdf(pdf_path: str) -> Dict[str, Any]:
    """Validate if a PDF file exists and is accessible.
    
    Args:
        pdf_path: Path to the PDF file to validate
    
    Returns:
        Dictionary with validation result
    """
    return await _validate_pdf(pdf_path)


def main():
    """Main entry point for the MCP server."""
    if not GZT_AVAILABLE:
        logger.error("gztextractor not available. Install with: pip install gztextractor")
        return 1
    
    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        logger.warning("OPENAI_API_KEY not set. Set it with: export OPENAI_API_KEY=your-key")
    
    # Initialize resources and prompts
    try:
        from .resources.sample_gazette import GazetteResources
        from .prompts.extraction_prompts import GazettePrompts
        
        GazetteResources(mcp)
        GazettePrompts(mcp)
        logger.info("Successfully registered gazette resources and prompts")
        
    except ImportError as e:
        logger.warning(f"Could not load resources/prompts: {e}")
    
    mcp.run()


if __name__ == "__main__":
    main()
