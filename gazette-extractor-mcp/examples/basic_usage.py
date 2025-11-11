#!/usr/bin/env python3
"""Basic usage example for gazette-mcp-server."""

import asyncio
import json
from pathlib import Path

# Example usage with the MCP client
# This demonstrates how to use the server programmatically


def example_usage():
    """Example of how to use the gazette-mcp-server."""
    
    print("🗞️ Gazette MCP Server Usage Examples")
    print("=" * 50)
    
    # Example 1: List supported types
    print("\n1. Supported Extraction Types:")
    print("   - ministry-initial: Extract initial ministry structures")
    print("   - ministry-amendment: Process amendments (ADD/OMIT/RENUMBER)")
    print("   - ministry-amendment-table: Handle amendment tables")
    print("   - persons: Extract personnel appointments")
    
    # Example 2: Server configuration
    print("\n2. Server Configuration:")
    print("   export OPENAI_API_KEY=your-openai-api-key")
    print("   gazette-mcp-server")
    
    # Example 3: Using with Claude Desktop
    print("\n3. Claude Desktop Configuration:")
    config = {
        "mcpServers": {
            "gazette-extractor": {
                "command": "gazette-mcp-server",
                "env": {
                    "OPENAI_API_KEY": "your-openai-api-key"
                }
            }
        }
    }
    print(json.dumps(config, indent=2))
    
    # Example 4: Using with MCP Inspector
    print("\n4. Testing with MCP Inspector:")
    print("   pip install mcp")
    print("   mcp dev src/gazette_mcp_server/server.py")
    
    # Example 5: Docker usage
    print("\n5. Docker Usage:")
    print("   docker build -t gazette-mcp-server .")
    print("   docker run -e OPENAI_API_KEY=your-key gazette-mcp-server")


if __name__ == "__main__":
    example_usage()
