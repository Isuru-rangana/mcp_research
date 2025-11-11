"""Tests for the MCP server."""

import pytest
from unittest.mock import patch, MagicMock
from pathlib import Path

# Import the actual underlying functions, not the FastMCP wrapped versions
from gazette_mcp_server.server import (
    _extract_ministry_initial,
    _extract_ministry_amendment,
    _extract_ministry_amendment_table,
    _extract_persons,
    _list_supported_types,
    _validate_pdf
)


class TestExtractionTools:
    """Test extraction tools."""
    
    @pytest.mark.asyncio
    async def test_list_supported_types(self):
        """Test listing supported extraction types."""
        result = await _list_supported_types()
        
        assert result["success"] is True
        assert len(result["supported_types"]) == 4
        assert any(t["type"] == "ministry-initial" for t in result["supported_types"])
    
    @pytest.mark.asyncio
    async def test_validate_pdf_success(self, tmp_path):
        """Test PDF validation with valid file."""
        pdf_file = tmp_path / "test.pdf"
        pdf_file.write_text("test content")
        
        result = await _validate_pdf(str(pdf_file))
        
        assert result["success"] is True
        assert result["valid"] is True
        assert result["exists"] is True
    
    @pytest.mark.asyncio
    async def test_validate_pdf_not_found(self):
        """Test PDF validation with non-existent file."""
        result = await _validate_pdf("/nonexistent/file.pdf")
        
        assert result["success"] is True
        assert result["valid"] is False
        assert result["exists"] is False
    
    @pytest.mark.asyncio
    @patch('gazette_mcp_server.server.GZT_AVAILABLE', True)
    @patch('gazette_mcp_server.server.run_pipeline')
    async def test_extract_ministry_initial_success(self, mock_run_pipeline, tmp_path):
        """Test successful ministry initial extraction."""
        pdf_file = tmp_path / "test.pdf"
        pdf_file.write_text("test content")
        
        mock_run_pipeline.return_value = {"test": "data"}
        
        result = await _extract_ministry_initial(str(pdf_file))
        
        assert result["success"] is True
        assert result["extraction_type"] == "ministry-initial"
        assert "data" in result
    
    @pytest.mark.asyncio
    @patch('gazette_mcp_server.server.GZT_AVAILABLE', True)
    @patch('gazette_mcp_server.server.run_pipeline')
    async def test_extract_ministry_initial_file_not_found(self, mock_run_pipeline):
        """Test extraction with non-existent file."""
        result = await _extract_ministry_initial("/nonexistent/file.pdf")
        
        assert result["success"] is False
        assert "error" in result
    
    @pytest.mark.asyncio
    @patch('gazette_mcp_server.server.GZT_AVAILABLE', False)
    async def test_extract_ministry_initial_no_gztextractor(self):
        """Test extraction when gztextractor is not available."""
        result = await _extract_ministry_initial("/some/file.pdf")
        
        assert result["success"] is False
        assert "gztextractor not available" in result["error"]
    
    @pytest.mark.asyncio
    @patch('gazette_mcp_server.server.GZT_AVAILABLE', True)
    @patch('gazette_mcp_server.server.run_pipeline')
    async def test_extract_persons_success(self, mock_run_pipeline, tmp_path):
        """Test successful persons extraction."""
        pdf_file = tmp_path / "test.pdf"
        pdf_file.write_text("test content")
        
        mock_run_pipeline.return_value = {"persons": ["test"]}
        
        result = await _extract_persons(str(pdf_file))
        
        assert result["success"] is True
        assert result["extraction_type"] == "persons"
        assert "data" in result


class TestConfiguration:
    """Test configuration handling."""
    
    def test_server_initialization(self):
        """Test server initialization."""
        from gazette_mcp_server.server import mcp
        
        assert mcp.name == "gazette-extractor"
        assert mcp.version == "0.1.0"
