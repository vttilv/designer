# Quick Start Guide - Canva MCP Server

Get up and running with the Canva MCP Server in under 5 minutes!

## Prerequisites Checklist

Before starting, ensure you have:
- [ ] Python 3.10 or higher installed
- [ ] Claude Desktop installed
- [ ] Canva account with API access
- [ ] Text editor for configuration

## Step-by-Step Setup

### 1. Install Dependencies (2 minutes)

```bash
# Navigate to the server directory
cd /path/to/canva-mcp-server

# Install required packages
pip install -r requirements.txt
```

### 2. Get Canva API Credentials (5 minutes)

1. Go to [Canva Developers Portal](https://www.canva.com/developers/)
2. Click "Create an App"
3. Fill in app details:
   - **App Name**: Claude MCP Integration
   - **App Type**: Web app
   - **Description**: MCP server for Claude AI integration
4. Note your credentials:
   - Client ID
   - Client Secret
   - API Key
5. Set up OAuth redirect (if required)

### 3. Configure Claude Desktop (1 minute)

#### Find Your Configuration File

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`  
**Windows**: `%APPDATA%/Claude/claude_desktop_config.json`  
**Linux**: `~/.config/Claude/claude_desktop_config.json`

#### Edit Configuration

1. Open the configuration file (create it if it doesn't exist)
2. Copy the example configuration from `claude_desktop_config.example.json`
3. Update these values:
   - Replace `/absolute/path/to/canva_mcp_server.py` with actual path
   - Add your `CANVA_API_KEY`
   - Add your `CANVA_CLIENT_ID`
   - Add your `CANVA_CLIENT_SECRET`

**Example** (macOS):
```json
{
  "mcpServers": {
    "canva": {
      "command": "python",
      "args": [
        "/Users/yourname/mcp-servers/canva_mcp_server.py"
      ],
      "env": {
        "CANVA_API_KEY": "abc123xyz789",
        "CANVA_CLIENT_ID": "client_abc123",
        "CANVA_CLIENT_SECRET": "secret_xyz789"
      }
    }
  }
}
```

### 4. Restart Claude Desktop (30 seconds)

1. Quit Claude Desktop completely
2. Reopen Claude Desktop
3. The Canva MCP server should now be available

### 5. Test the Connection (1 minute)

Open a new conversation in Claude and try:

```
Search for business card templates in Canva
```

If configured correctly, Claude will use the `search_designs` tool and return results!

## Quick Tests

Try these commands to verify everything works:

### Test 1: Search
```
Find presentation templates about marketing
```

### Test 2: Get Details
```
Get details about design DAF123abc
```
*(Replace with an actual design ID from your search results)*

### Test 3: Extract Content
```
What text is on the first page of design DAF123abc?
```

## Troubleshooting

### "Server not found" error

**Solution**: Check that:
1. Configuration file path is correct
2. Python path is valid (`which python` on macOS/Linux, `where python` on Windows)
3. Server file path is absolute (not relative)
4. JSON syntax is valid (no trailing commas, proper quotes)

### "Authentication failed" error

**Solution**: Verify that:
1. API credentials are correct (no extra spaces)
2. Environment variables are properly set
3. Your Canva app has necessary permissions
4. API key hasn't expired

### Server starts but tools don't work

**Solution**: 
1. Check server logs in Claude Desktop
2. Verify Canva API is accessible
3. Test credentials with Canva API directly
4. Ensure you have internet connectivity

### Python package errors

**Solution**:
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Or install individually
pip install --upgrade mcp httpx pydantic
```

## Next Steps

Once everything is working:

1. **Explore Templates**: Ask Claude to find different types of templates
2. **Extract Content**: Use the server to analyze existing designs
3. **Batch Operations**: Have Claude work with multiple designs
4. **Customize**: Extend the server with additional tools

## Common Use Cases

### Template Discovery
```
Find all social media templates suitable for Instagram posts
```

### Content Analysis
```
Extract all text from my presentation about Q4 results
```

### Design Inventory
```
List all my designs created in the last month
```

### Multi-Page Navigation
```
Show me thumbnails of all pages in design DAF123abc
```

## Getting Help

If you encounter issues:

1. **Check Server Logs**: Claude Desktop menu → View Logs
2. **Verify Syntax**: Run `python -m py_compile canva_mcp_server.py`
3. **Test Manually**: Run server in terminal to see errors
4. **Review Documentation**: See README.md for detailed info

## Configuration Tips

### Multiple Environments

Use different configurations for development and production:

```json
{
  "mcpServers": {
    "canva-dev": {
      "command": "python",
      "args": ["/path/to/dev/canva_mcp_server.py"],
      "env": {"CANVA_API_KEY": "dev_key"}
    },
    "canva-prod": {
      "command": "python",
      "args": ["/path/to/prod/canva_mcp_server.py"],
      "env": {"CANVA_API_KEY": "prod_key"}
    }
  }
}
```

### Security Best Practices

1. **Never commit credentials**: Keep API keys out of version control
2. **Use environment variables**: Store sensitive data separately
3. **Rotate keys regularly**: Update API keys periodically
4. **Limit permissions**: Only grant necessary Canva API scopes

## Success Indicators

You'll know everything is working when:

- ✅ Claude can search for Canva designs
- ✅ Claude can retrieve design details
- ✅ Claude can extract text content
- ✅ Claude can list design pages
- ✅ No authentication errors appear
- ✅ Results appear in under 5 seconds

## Ready to Go!

Your Canva MCP Server is now set up! Start using Claude to interact with your Canva designs and templates.

Happy designing! 🎨
