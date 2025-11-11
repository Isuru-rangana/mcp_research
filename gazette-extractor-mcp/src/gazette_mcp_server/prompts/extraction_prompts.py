"""MCP prompts for gazette extraction workflows."""

import json
from typing import Dict, Any, List

from fastmcp import FastMCP


class GazettePrompts:
    """MCP prompts for gazette extraction and analysis workflows."""
    
    def __init__(self, mcp: FastMCP):
        self.mcp = mcp
        self._register_prompts()
    
    def _register_prompts(self):
        """Register all gazette-related prompts."""
        
        @self.mcp.prompt()
        def analyze_gazette_extraction() -> str:
            """Prompt for analyzing gazette extraction results."""
            return """
            You are an expert analyst for Sri Lankan Government Gazette data. 
            
            When provided with extraction results, please:
            1. **Structure Analysis**: Identify the type of gazette (ministry initial, amendment, personnel changes)
            2. **Key Information**: Extract and highlight critical information
            3. **Impact Assessment**: Analyze the impact of changes on government structure
            4. **Cross-References**: Note any related gazettes or circulars mentioned
            5. **Action Items**: List any required follow-up actions
            
            Format your response as:
            - **Gazette Type**: [Type]
            - **Key Changes**: [Bullet points]
            - **Affected Entities**: [List]
            - **Effective Date**: [Date]
            - **Next Steps**: [Action items]
            """
        
        @self.mcp.prompt()
        def create_extraction_workflow() -> str:
            """Prompt for creating gazette extraction workflows."""
            return """
            Create a step-by-step workflow for extracting data from a Sri Lankan Government Gazette PDF.
            
            The workflow should include:
            1. **Pre-processing**: File validation and format checking
            2. **Type Identification**: Determine gazette type (ministry-initial, amendment, persons)
            3. **Extraction Strategy**: Choose appropriate extraction tool
            4. **Quality Checks**: Validate extracted data completeness
            5. **Output Formatting**: Structure data for downstream use
            
            For each step, provide:
            - Required tools/parameters
            - Expected outputs
            - Error handling approach
            - Quality metrics to check
            
            Use the available MCP tools:
            - validate_pdf for file validation
            - list_supported_types for type information
            - extract_* tools for specific extractions
            """
        
        @self.mcp.prompt()
        def ministry_structure_analysis() -> str:
            """Prompt for analyzing ministry structure changes."""
            return """
            Analyze ministry structure changes from gazette data.
            
            Focus on:
            1. **Organizational Changes**: New ministries, departments, or divisions
            2. **Subject Transfers**: Movement of subjects between ministries
            3. **Legal Framework**: New laws or amendments affecting structure
            4. **Reporting Lines**: Changes in hierarchy and reporting structure
            5. **Implementation Timeline**: When changes take effect
            
            Create a structured summary with:
            - Before/After comparison
            - Impact on existing processes
            - Resource implications
            - Stakeholder notifications required
            """
        
        @self.mcp.prompt()
        def personnel_change_summary() -> str:
            """Prompt for summarizing personnel changes."""
            return """
            Summarize personnel changes from gazette notifications.
            
            Structure your analysis:
            1. **Appointment Summary**: New appointments with roles and effective dates
            2. **Termination Summary**: Departures and end dates
            3. **Reassignment Summary**: Internal transfers and role changes
            4. **Key Personnel Impact**: Changes affecting senior positions
            5. **Succession Planning**: Notable promotions or acting appointments
            
            Format as:
            - **Total Changes**: [Count by type]
            - **Key Appointments**: [Role, Person, Date]
            - **Critical Departures**: [Role, Person, Date]
            - **Organizational Impact**: [Brief analysis]
            """
        
        @self.mcp.prompt()
        def amendment_impact_analysis() -> str:
            """Prompt for analyzing amendment impacts."""
            return """
            Analyze the impact of gazette amendments.
            
            Consider:
            1. **ADD Operations**: New additions and their implications
            2. **OMIT Operations**: Removals and affected areas
            3. **RENUMBER Operations**: Reordering impacts
            4. **Cross-References**: Related amendments or circulars
            5. **Implementation Requirements**: Steps needed for compliance
            
            Provide:
            - Amendment type breakdown
            - Affected ministries/departments
            - Compliance timeline
            - Communication requirements
            - Risk assessment
            """
        
        @self.mcp.prompt()
        def data_quality_check() -> str:
            """Prompt for checking extraction data quality."""
            return """
            Perform quality checks on extracted gazette data.
            
            Check for:
            1. **Completeness**: All required fields present
            2. **Consistency**: Data format across similar entries
            3. **Accuracy**: Cross-reference with gazette text
            4. **Timeliness**: Effective dates and validity
            5. **Uniqueness**: No duplicate entries
            
            Quality Metrics:
            - Field completion rate
            - Format consistency score
            - Date validity check
            - Reference accuracy
            - Overall data integrity score
            
            Provide recommendations for any issues found.
            """
        
        @self.mcp.prompt()
        def batch_extraction_guide() -> str:
            """Prompt for batch extraction workflows."""
            return """
            Create a guide for batch processing multiple gazettes.
            
            Include:
            1. **File Organization**: Naming conventions and folder structure
            2. **Processing Order**: Prioritization based on type and date
            3. **Error Handling**: Strategies for failed extractions
            4. **Progress Tracking**: Monitoring extraction status
            5. **Result Aggregation**: Combining results across gazettes
            
            Workflow Steps:
            - Pre-process validation
            - Type identification
            - Batch extraction execution
            - Quality assurance
            - Result consolidation
            - Exception handling
            """
