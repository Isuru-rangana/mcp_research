# 🗞️ Gazette MCP Server

A production-grade MCP (Model Context Protocol) server for extracting structured data from Sri Lankan Government Gazettes using Large Language Models (LLM).

## ✨ Features

- **Complete MCP Integration** - Exposes gazette extraction as MCP tools
- **All Extraction Types** - Supports all 4 gztextractor extraction types
- **Production Ready** - Type hints, error handling, logging, and validation
- **Docker Support** - Containerized deployment
- **Environment Configuration** - Flexible configuration management
- **Comprehensive Testing** - Full test suite included

## 🚀 Quick Start

### Installation

```bash
# Install from source
pip install -e .

# Or install from PyPI (when published)
pip install gazette-mcp-server
```

### Prerequisites

1. **OpenAI API Key** - Set your OpenAI API key:
   ```bash
   export OPENAI_API_KEY=your-openai-api-key-here
   ```

2. **gztextractor** - The underlying extraction library will be installed automatically

### Running the Server

```bash
# Start the MCP server
gazette-mcp-server

# Or run directly with Python
python -m gazette_mcp_server.server
```

## 🔧 MCP Tools

The server exposes these MCP tools for LLM interaction:

### Core Extraction Tools

| Tool | Description |
|------|-------------|
| `extract_ministry_initial` | Extract initial ministry structures |
| `extract_ministry_amendment` | Process amendments (ADD/OMIT/RENUMBER) |
| `extract_ministry_amendment_table` | Handle amendment tables |
| `extract_persons` | Extract personnel appointments |

### Utility Tools

| Tool | Description |
|------|-------------|
| `list_supported_types` | List all supported extraction types |
| `validate_pdf` | Validate PDF before extraction |

## 📋 Usage Examples

### With Claude Desktop

Add to your Claude Desktop configuration (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "gazette-extractor": {
      "command": "gazette-mcp-server",
      "env": {
        "OPENAI_API_KEY": "your-openai-api-key"
      }
    }
  }
}
```

### With MCP Inspector

```bash
pip install mcp
mcp dev src/gazette_mcp_server/server.py
```

### Programmatic Usage

```python
from gazette_mcp_server.server import extract_ministry_initial

# Extract data from a gazette PDF
result = await extract_ministry_initial(
    pdf_path="path/to/gazette.pdf",
    output_path="./output"
)

if result["success"]:
    print("Extracted data:", result["data"])
else:
    print("Error:", result["error"])
```

## 🏗️ Project Structure

```
gazette-mcp-server/
├── src/gazette_mcp_server/
│   ├── __init__.py
│   ├── server.py          # Main MCP server
│   ├── config.py          # Configuration management
│   ├── exceptions.py      # Custom exceptions
│   ├── utils.py           # Utility functions
│   ├── tools/             # MCP tools
│   ├── resources/         # MCP resources
│   └── prompts/           # MCP prompts
├── tests/                 # Test suite
├── examples/              # Usage examples
├── pyproject.toml         # Project configuration
└── README.md             # This file
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for gztextractor | Required |
| `DEFAULT_OUTPUT_PATH` | Default output directory | `./output` |
| `MAX_FILE_SIZE_MB` | Maximum PDF file size | `50` |
| `LOG_LEVEL` | Logging level | `INFO` |

### Configuration File

Create a `.env` file:

```bash
OPENAI_API_KEY=your-openai-api-key
DEFAULT_OUTPUT_PATH=./output
MAX_FILE_SIZE_MB=50
LOG_LEVEL=INFO
```



## 🧪 Testing

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/

# Run with coverage
pytest tests/ --cov=gazette_mcp_server
```

## 📄 Supported Extraction Types

| Type | Description | Output Format |
|------|-------------|---------------|
| `ministry-initial` | Initial ministry structures | Ministers with subjects, departments, laws |
| `ministry-amendment` | Gazette amendments | ADD/OMIT/RENUMBER changes |
| `ministry-amendment-table` | Amendment table format | Combined ministry and amendment data |
| `persons` | Personnel appointments | ADD/TERMINATE/RENAME personnel changes |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run the test suite
6. Submit a pull request



## 🔗 Links

- [gztextractor](https://github.com/LDFLK/gztextractor) - Underlying extraction library
- [FastMCP](https://gofastmcp.com) - MCP server framework
- [MCP Specification](https://modelcontextprotocol.io) - Official MCP docs
