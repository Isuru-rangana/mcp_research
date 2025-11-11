"""Sample gazette data resources for MCP server."""

import json
from pathlib import Path
from typing import Any, Dict

from fastmcp import FastMCP


class GazetteResources:
    """Resources for providing sample gazette data and templates."""
    
    def __init__(self, mcp: FastMCP):
        self.mcp = mcp
        self._register_resources()
    
    def _register_resources(self):
        """Register all gazette-related resources."""
        
        @self.mcp.resource("gazette://sample/ministry-structure")
        def sample_ministry_structure() -> Dict[str, Any]:
            """Sample ministry structure data for testing extraction."""
            return {
                "ministry": "Ministry of Public Administration",
                "subjects": [
                    "Public Service Management",
                    "Administrative Reforms",
                    "Government Institutions"
                ],
                "departments": [
                    "Department of Public Administration",
                    "Management Services Office",
                    "Training Institutions"
                ],
                "laws": [
                    "Public Service Commission Act",
                    "Administrative Reforms Law"
                ]
            }
        
        @self.mcp.resource("gazette://sample/personnel-change")
        def sample_personnel_change() -> Dict[str, Any]:
            """Sample personnel change data for testing."""
            return {
                "type": "ADD",
                "person": {
                    "name": "John Doe",
                    "position": "Senior Assistant Secretary",
                    "ministry": "Ministry of Finance",
                    "effective_date": "2024-01-15"
                },
                "reference": "Gazette No. 2345/12",
                "conditions": [
                    "Subject to approval",
                    "Probationary period of 6 months"
                ]
            }
        
        @self.mcp.resource("gazette://sample/amendment")
        def sample_amendment() -> Dict[str, Any]:
            """Sample amendment data for testing."""
            return {
                "type": "ADD",
                "ministry": "Ministry of Health",
                "subject": "Public Health Services",
                "details": {
                    "previous_text": "National Hospital Services",
                    "new_text": "National Hospital Services and Community Health Programs",
                    "effective_date": "2024-02-01"
                },
                "gazette_reference": "Extraordinary Gazette No. 2346/45"
            }
        
        @self.mcp.resource("gazette://templates/extraction-request")
        def extraction_request_template() -> Dict[str, Any]:
            """Template for extraction requests."""
            return {
                "template": {
                    "pdf_path": "/path/to/gazette.pdf",
                    "output_path": "./output",
                    "extraction_type": "ministry-initial",
                    "options": {
                        "include_metadata": True,
                        "format": "json",
                        "validate_output": True
                    }
                },
                "description": "Use this template for gazette extraction requests",
                "supported_types": [
                    "ministry-initial",
                    "ministry-amendment", 
                    "ministry-amendment-table",
                    "persons"
                ]
            }
        
        @self.mcp.resource("gazette://validation/schema")
        def validation_schema() -> Dict[str, Any]:
            """Schema definitions for validating extracted data."""
            return {
                "ministry_initial": {
                    "required_fields": ["ministry", "subjects", "departments"],
                    "optional_fields": ["laws", "effective_date", "gazette_reference"],
                    "data_types": {
                        "ministry": "string",
                        "subjects": "array[string]",
                        "departments": "array[string]",
                        "laws": "array[string]"
                    }
                },
                "personnel_changes": {
                    "required_fields": ["type", "person", "effective_date"],
                    "optional_fields": ["conditions", "reference"],
                    "valid_types": ["ADD", "TERMINATE", "RENAME"]
                }
            }
        
        @self.mcp.resource("gazette://examples/file-formats")
        def file_format_examples() -> Dict[str, Any]:
            """Examples of supported file formats and naming conventions."""
            return {
                "supported_formats": ["PDF"],
                "naming_conventions": {
                    "standard": "gazette_YYYY_MM_DD_type.pdf",
                    "government": "Gazette_No_XXXX_YYYY-MM-DD.pdf",
                    "extraordinary": "Extra_Gazette_No_XXXX_YYYY-MM-DD.pdf"
                },
                "size_limits": {
                    "max_file_size_mb": 50,
                    "recommended_size_mb": 25
                }
            }
