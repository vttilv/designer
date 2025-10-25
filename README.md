# Canva MCP Server

A Model Context Protocol (MCP) server that enables Claude to interact with Canva design templates and projects.

## Features

This MCP server provides Claude with the ability to:

- 🔍 **Search Designs**: Find Canva designs and templates by keyword
- 📋 **View Details**: Get comprehensive information about specific designs
- 📄 **Extract Content**: Read text content from designs for analysis or editing
- 📑 **Browse Pages**: Navigate through multi-page designs like presentations
- 🎨 **Template Discovery**: Find and explore Canva templates for various use cases

## Installation

### Prerequisites

- Python 3.10 or higher
- pip package manager
- Canva API credentials (see Configuration section)

### Setup

1. **Install required packages**:
```bash
pip install mcp anthropic-mcp httpx pydantic
```

2. **Download the server**:
```bash
# Save canva_mcp_server.py to your preferred location
# For example: ~/mcp-servers/canva_mcp_server.py
```

3. **Configure Claude Desktop** (see Configuration section below)

## Configuration

### Canva API Setup

This server requires Canva API credentials to function:

1. Visit [Canva Developers Portal](https://www.canva.com/developers/)
2. Create a new app and obtain your API credentials
3. Set up OAuth authentication for your app
4. Note your API key/credentials for configuration

### Claude Desktop Configuration

Add the following to your Claude Desktop configuration file:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`  
**Windows**: `%APPDATA%/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "canva": {
      "command": "python",
      "args": [
        "/absolute/path/to/canva_mcp_server.py"
      ],
      "env": {
        "CANVA_API_KEY": "your_api_key_here",
        "CANVA_CLIENT_ID": "your_client_id_here",
        "CANVA_CLIENT_SECRET": "your_client_secret_here"
      }
    }
  }
}
```

**Important**: Replace `/absolute/path/to/canva_mcp_server.py` with the actual path to your server file.

### Environment Variables

The server supports the following environment variables:

- `CANVA_API_KEY`: Your Canva API key (required)
- `CANVA_CLIENT_ID`: OAuth client ID (required for authenticated requests)
- `CANVA_CLIENT_SECRET`: OAuth client secret (required for authenticated requests)
- `CANVA_ACCESS_TOKEN`: Pre-configured access token (optional, for testing)

## Usage

Once configured, you can use these tools in your conversations with Claude:

### Search for Templates

```
Find business card templates in Canva
```

Claude will use the `search_designs` tool to find relevant templates.

### Get Design Details

```
Get details about the design with ID DAF123abc
```

Claude will use `get_design_details` to retrieve comprehensive information.

### Extract Text Content

```
Extract all text from the presentation design DAF123abc
```

Claude will use `get_design_content` to read the design's text.

### Browse Pages

```
Show me all pages in the design DAF123abc
```

Claude will use `list_design_pages` to display page information.

## Available Tools

### `search_designs`

Search for Canva designs and templates.

**Parameters**:
- `query` (optional): Search term (e.g., "business card", "presentation")
- `ownership` (optional): Filter by "any", "owned", or "shared" (default: "any")
- `sort_by` (optional): Sort order - "relevance", "modified_descending", etc.
- `response_format` (optional): "markdown" or "json" (default: "markdown")

**Example**:
```python
search_designs(query="social media template", ownership="owned")
```

### `get_design_details`

Get detailed information about a specific design.

**Parameters**:
- `design_id` (required): Unique design identifier
- `response_format` (optional): "markdown" or "json"

**Example**:
```python
get_design_details(design_id="DAF123abc")
```

### `get_design_content`

Extract text content from a design.

**Parameters**:
- `design_id` (required): Unique design identifier
- `pages` (optional): List of page numbers to extract (e.g., [1, 2, 3])
- `response_format` (optional): "markdown" or "json"

**Example**:
```python
get_design_content(design_id="DAF123abc", pages=[1, 3, 5])
```

### `list_design_pages`

List all pages in a multi-page design.

**Parameters**:
- `design_id` (required): Unique design identifier
- `offset` (optional): Pagination offset (default: 0)
- `limit` (optional): Maximum pages to return (default: 20, max: 100)
- `response_format` (optional): "markdown" or "json"

**Example**:
```python
list_design_pages(design_id="DAF123abc", limit=10)
```

## Production Deployment

### Implementing Real API Calls

This template includes mock responses. For production use:

1. **Install HTTP Client**:
```bash
pip install httpx
```

2. **Implement Authentication**:
   - Add OAuth 2.0 flow
   - Implement token refresh logic
   - Handle authentication errors

3. **Replace Mock Calls**:
   - Update `make_api_request()` function with real HTTP calls
   - Implement proper error handling
   - Add rate limiting logic

4. **Add Error Handling**:
   - Handle API rate limits
   - Implement retry logic with exponential backoff
   - Provide actionable error messages

### Example Production Implementation

```python
import httpx

async def make_api_request(endpoint: str, method: str = "GET", data: Optional[Dict] = None) -> Dict[str, Any]:
    """Make authenticated API request to Canva."""
    token = os.getenv("CANVA_ACCESS_TOKEN")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                method,
                f"{API_BASE_URL}{endpoint}",
                json=data,
                headers=headers,
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                raise Exception("Rate limit exceeded. Please try again later.")
            elif e.response.status_code == 401:
                raise Exception("Authentication failed. Check API credentials.")
            else:
                raise Exception(f"API error: {e.response.status_code}")
        except Exception as e:
            raise Exception(f"Request failed: {str(e)}")
```

## Development

### Testing

To test the server without Claude Desktop:

```bash
# Verify syntax
python -m py_compile canva_mcp_server.py

# Test in tmux (server will wait for stdin)
tmux new-session -d -s mcp 'python canva_mcp_server.py'
```

### Creating Evaluations

Follow the MCP evaluation guide to create test cases:

1. Create 10 realistic questions that test tool capabilities
2. Verify each question has a stable, verifiable answer
3. Ensure questions require multiple tool calls
4. Test with both simple and complex scenarios

Example evaluation questions:
- "Find all presentation templates about marketing and list their titles"
- "Get the text content from page 1 of design DAF123abc"
- "How many pages does the design with ID DAF456def have?"

## Troubleshooting

### Server Not Appearing in Claude

1. Check configuration file path and JSON syntax
2. Verify Python path is correct
3. Check that all required packages are installed
4. Restart Claude Desktop after configuration changes

### Authentication Errors

1. Verify API credentials are correct
2. Check that OAuth tokens haven't expired
3. Ensure your Canva app has proper permissions
4. Test credentials with Canva API directly

### Rate Limiting

If you hit rate limits:
1. Implement caching for frequently accessed designs
2. Add exponential backoff retry logic
3. Consider batching requests where possible
4. Monitor your API usage in Canva developer dashboard

## Best Practices

1. **Use Markdown Format**: Default to markdown for better readability
2. **Specific Searches**: Use detailed queries for better results
3. **Check Details First**: Use `get_design_details` before extracting content
4. **Paginate Large Results**: Use offset/limit for designs with many pages
5. **Handle Errors Gracefully**: The server provides actionable error messages

## Limitations

- Character limit: 25,000 characters per response
- Mock implementation requires production API integration
- Some Canva design types may not support all operations
- Rate limits apply based on your Canva API plan

## Contributing

To extend this server:

1. Add new tools following MCP best practices
2. Implement proper input validation with Pydantic
3. Provide comprehensive docstrings
4. Include error handling and actionable messages
5. Add evaluation test cases

## Resources

- [Canva API Documentation](https://www.canva.com/developers/docs)
- [MCP Protocol Specification](https://modelcontextprotocol.io)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [Claude Desktop Configuration](https://docs.claude.com)

## License

MIT License - See LICENSE file for details

## Support

For issues or questions:
- Canva API: [Canva Developer Support](https://www.canva.com/developers/support)
- MCP Protocol: [MCP Documentation](https://modelcontextprotocol.io)
- This Server: Open an issue in the repository
