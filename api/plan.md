# Plan: Convert FastAPI App to HTTP MCP Server with UV and FastMCP

## Current FastAPI App Analysis

- **Purpose**: docTR API for OCR, text detection, recognition, and key information extraction
- **Structure**: 4 main routes (ocr, detection, recognition, kie) with file upload capabilities
- **Current Dependencies**: Uses Poetry with python-doctr, FastAPI, uvicorn
- **Default Models**: Uses `db_resnet50` for text detection, `crnn_vgg16_bn` for recognition

## HTTP MCP Server Conversion Plan with UV and FastMCP

### 1. Migrate from Poetry to UV

- [ ] Convert existing `pyproject.toml` from Poetry format to UV/standard format
- [ ] Remove Poetry-specific sections and add UV-compatible dependencies
- [ ] Add `mcp` package (from modelcontextprotocol/python-sdk)

### 2. Create FastMCP Server Structure

- [ ] Create new `mcp_server.py` using `FastMCP` class
- [ ] Transform existing routes into MCP tools using `@mcp.tool()` decorators:
  - [ ] `perform_ocr` → OCR tool for full document analysis
  - [ ] `text_detection` → Detection tool for finding text regions
  - [ ] `text_recognition` → Recognition tool for reading text from images
  - [ ] `kie_prediction` → Key Information Extraction tool

### 3. Adapt File Handling for MCP Tools

- [ ] Convert from FastAPI's `UploadFile` to file path parameters in MCP tools
- [ ] Update `get_documents()` utility to handle file paths instead of upload streams
- [ ] Preserve existing image processing and docTR integration

### 4. Implement Tool Schemas

- [ ] Convert Pydantic models (OCRIn, DetectionIn, etc.) to MCP tool parameters
- [ ] Add proper type hints and docstrings for tool auto-documentation
- [ ] Include examples and descriptions for each tool parameter

### 5. Server Configuration & Deployment

- [ ] Configure FastMCP with CORS for browser clients if needed
- [ ] Set up proper error handling and validation
- [ ] Configure server binding (localhost for security)
- [ ] Add health check and server info endpoints

### 6. UV Workflow & Scripts

- [ ] Create UV-compatible run scripts
- [ ] Set up development environment with UV
- [ ] Ensure docTR dependencies work with UV

### 7. Testing & Validation

- [ ] Test MCP tool discovery and execution
- [ ] Verify file handling works correctly
- [ ] Test with MCP clients (Claude, etc.)
- [ ] Validate all original functionality is preserved

## Key Benefits

- **Simple Implementation**: FastMCP handles all MCP protocol complexity
- **Type Safety**: Automatic tool schema generation from Python types
- **HTTP Native**: Built for HTTP transport with proper CORS support
- **Preserves Functionality**: All existing docTR capabilities maintained
- **Modern Tooling**: UV for fast dependency management

## Implementation Notes

- FastMCP automatically handles JSON-RPC, tool discovery, and protocol compliance
- Tool parameters are automatically validated using Python type hints
- Server can be mounted to existing ASGI applications if needed
- CORS configuration available for browser-based MCP clients

## Progress Tracking

Update this file as each task is completed by checking off the boxes above.
