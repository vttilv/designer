#!/usr/bin/env python3
"""
Canva MCP Server - Design Templates Integration

This MCP server enables Claude to interact with Canva design templates,
allowing it to search for designs, view template details, create new designs,
and export content.
"""

import os
import asyncio
import json
from typing import Optional, List, Dict, Any
from enum import Enum

try:
    from mcp.server import Server
    from mcp.types import Tool, TextContent
    import mcp.server.stdio
    from pydantic import BaseModel, Field, field_validator
except ImportError as e:
    print(f"Error: Required package not found: {e}")
    print("Please install: pip install mcp anthropic-mcp")
    exit(1)

# Constants
CHARACTER_LIMIT = 25000
API_BASE_URL = "https://api.canva.com/rest/v1"

# Response format enums
class ResponseFormat(str, Enum):
    """Output format for tool responses."""
    JSON = "json"
    MARKDOWN = "markdown"

class DesignOwnership(str, Enum):
    """Filter for design ownership."""
    ANY = "any"
    OWNED = "owned"
    SHARED = "shared"

class SortBy(str, Enum):
    """Sort order options for designs."""
    RELEVANCE = "relevance"
    MODIFIED_DESC = "modified_descending"
    MODIFIED_ASC = "modified_ascending"
    TITLE_DESC = "title_descending"
    TITLE_ASC = "title_ascending"

# Pydantic Models for Input Validation
class SearchDesignsInput(BaseModel):
    """Input schema for searching Canva designs and templates."""
    
    query: Optional[str] = Field(
        None,
        description="Search term to filter designs by title or content. Examples: 'business card', 'social media template', 'presentation'",
        max_length=200
    )
    ownership: DesignOwnership = Field(
        default=DesignOwnership.ANY,
        description="Filter designs by ownership: 'any' (default), 'owned', or 'shared'"
    )
    sort_by: SortBy = Field(
        default=SortBy.RELEVANCE,
        description="Sort order. Use 'relevance' when query is provided, otherwise use time/title based sorting"
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' (default, human-readable) or 'json' (structured data)"
    )

    @field_validator('sort_by')
    @classmethod
    def validate_sort_with_query(cls, v, info):
        """Ensure relevance sort is used when query is present."""
        if info.data.get('query') and v != SortBy.RELEVANCE:
            return SortBy.RELEVANCE
        return v

class GetDesignInput(BaseModel):
    """Input schema for getting detailed information about a specific design."""
    
    design_id: str = Field(
        ...,
        description="Unique identifier of the design. Obtained from search_designs results. Example: 'DAFKlkjasdf'",
        min_length=1,
        max_length=50,
        pattern=r'^[a-zA-Z0-9_-]+$'
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' (default, human-readable) or 'json' (structured data)"
    )

class GetDesignContentInput(BaseModel):
    """Input schema for extracting text content from a design."""
    
    design_id: str = Field(
        ...,
        description="Unique identifier of the design. Example: 'DAFKlkjasdf'",
        min_length=1,
        max_length=50,
        pattern=r'^[a-zA-Z0-9_-]+$'
    )
    pages: Optional[List[int]] = Field(
        None,
        description="Optional list of specific page numbers (1-indexed) to get content from. If not specified, retrieves all pages. Example: [1, 2, 3]"
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' (default, human-readable) or 'json' (structured data)"
    )

class ListDesignPagesInput(BaseModel):
    """Input schema for listing pages in a design."""
    
    design_id: str = Field(
        ...,
        description="Unique identifier of the design. Example: 'DAFKlkjasdf'",
        min_length=1,
        max_length=50,
        pattern=r'^[a-zA-Z0-9_-]+$'
    )
    offset: int = Field(
        default=0,
        description="Number of pages to skip for pagination",
        ge=0
    )
    limit: int = Field(
        default=20,
        description="Maximum number of pages to return",
        ge=1,
        le=100
    )
    response_format: ResponseFormat = Field(
        default=ResponseFormat.MARKDOWN,
        description="Output format: 'markdown' (default, human-readable) or 'json' (structured data)"
    )

# Initialize MCP Server
mcp = Server("canva-mcp-server")

# Utility Functions
def truncate_text(text: str, max_length: int = CHARACTER_LIMIT) -> str:
    """Truncate text to maximum length with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."

def format_design_markdown(design: Dict[str, Any]) -> str:
    """Format a single design as markdown."""
    title = design.get('title', 'Untitled Design')
    design_id = design.get('id', 'Unknown')
    design_type = design.get('design_type', 'Unknown')
    thumbnail = design.get('thumbnail', {}).get('url', '')
    edit_url = design.get('urls', {}).get('edit_url', '')
    view_url = design.get('urls', {}).get('view_url', '')
    created = design.get('created_at', 'Unknown')
    updated = design.get('updated_at', 'Unknown')
    owner = design.get('owner', {}).get('name', 'Unknown')
    
    result = f"## {title}\n\n"
    result += f"- **Design ID**: `{design_id}`\n"
    result += f"- **Type**: {design_type}\n"
    result += f"- **Owner**: {owner}\n"
    result += f"- **Created**: {created}\n"
    result += f"- **Updated**: {updated}\n"
    
    if edit_url:
        result += f"- **Edit URL**: {edit_url}\n"
    if view_url:
        result += f"- **View URL**: {view_url}\n"
    if thumbnail:
        result += f"- **Thumbnail**: {thumbnail}\n"
    
    return result + "\n"

def format_designs_list_markdown(designs: List[Dict[str, Any]], total: int) -> str:
    """Format a list of designs as markdown."""
    if not designs:
        return "No designs found."
    
    result = f"# Found {len(designs)} design(s) (Total available: {total})\n\n"
    for design in designs:
        result += format_design_markdown(design)
    
    return truncate_text(result)

def format_page_markdown(page: Dict[str, Any], index: int) -> str:
    """Format a single page as markdown."""
    thumbnail = page.get('thumbnail', {}).get('url', '')
    result = f"### Page {index + 1}\n"
    if thumbnail:
        result += f"- **Thumbnail**: {thumbnail}\n"
    return result + "\n"

async def make_api_request(endpoint: str, method: str = "GET", data: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Make an API request to Canva.
    
    Note: This is a mock implementation. In production, you would:
    1. Use actual HTTP client (httpx or aiohttp)
    2. Handle authentication (OAuth tokens)
    3. Implement proper error handling
    4. Handle rate limiting
    """
    # Mock response for demonstration
    # In production, replace with actual API calls:
    # async with httpx.AsyncClient() as client:
    #     response = await client.request(method, f"{API_BASE_URL}{endpoint}", json=data)
    #     return response.json()
    
    raise NotImplementedError(
        "This is a template MCP server. To use with real Canva API:\n"
        "1. Obtain Canva API credentials from https://www.canva.com/developers/\n"
        "2. Implement OAuth authentication\n"
        "3. Replace mock API calls with actual HTTP requests\n"
        "4. Add proper error handling and rate limiting"
    )

# MCP Tools
@mcp.tool()
async def search_designs(
    query: Optional[str] = None,
    ownership: str = "any",
    sort_by: str = "relevance",
    response_format: str = "markdown"
) -> str:
    """
    Search for Canva designs and templates.
    
    Use this tool to find existing designs, templates, or projects in Canva.
    Perfect for discovering templates to use as starting points for new projects.
    
    Args:
        query: Search term (e.g., "business card", "presentation template")
        ownership: Filter by ownership - "any", "owned", or "shared"
        sort_by: Sort order - "relevance", "modified_descending", "modified_ascending", 
                 "title_descending", or "title_ascending"
        response_format: Output format - "markdown" or "json"
    
    Returns:
        List of matching designs with titles, IDs, types, thumbnails, and URLs
    
    Example Usage:
        - Find presentation templates: search_designs(query="presentation template")
        - Find your own designs: search_designs(ownership="owned")
        - Browse recent designs: search_designs(sort_by="modified_descending")
    
    Error Handling:
        - If no results found, returns empty list
        - If query + non-relevance sort: automatically uses relevance sort
        - API errors return actionable error messages
    """
    try:
        # Validate and parse input
        input_data = SearchDesignsInput(
            query=query,
            ownership=DesignOwnership(ownership),
            sort_by=SortBy(sort_by),
            response_format=ResponseFormat(response_format)
        )
        
        # Build API request
        params = {
            "ownership": input_data.ownership.value,
            "sort_by": input_data.sort_by.value
        }
        if input_data.query:
            params["query"] = input_data.query
        
        # Make API call (mock in this template)
        # In production: result = await make_api_request("/designs", params=params)
        
        # Mock response for demonstration
        mock_designs = [
            {
                "id": "DAF123abc",
                "title": "Business Card Template",
                "design_type": "business_card",
                "owner": {"name": "User Name"},
                "thumbnail": {"url": "https://example.com/thumb1.jpg"},
                "urls": {
                    "edit_url": "https://www.canva.com/design/DAF123abc/edit",
                    "view_url": "https://www.canva.com/design/DAF123abc/view"
                },
                "created_at": "2024-01-15T10:30:00Z",
                "updated_at": "2024-10-20T14:22:00Z"
            }
        ]
        
        result = {
            "items": mock_designs,
            "total": len(mock_designs)
        }
        
        # Format response
        if input_data.response_format == ResponseFormat.JSON:
            return json.dumps(result, indent=2)
        else:
            return format_designs_list_markdown(result.get("items", []), result.get("total", 0))
    
    except Exception as e:
        return f"Error searching designs: {str(e)}\n\nTo resolve:\n- Check that parameters are valid\n- Verify API credentials are configured\n- Try simplifying your search query"

@mcp.tool()
async def get_design_details(
    design_id: str,
    response_format: str = "markdown"
) -> str:
    """
    Get detailed information about a specific Canva design.
    
    Use this tool to retrieve comprehensive details about a design including:
    - Design title and type
    - Owner information
    - Edit and view URLs
    - Thumbnail image
    - Creation and modification dates
    - Page count (for multi-page designs)
    
    Args:
        design_id: Unique design identifier (from search_designs results)
        response_format: Output format - "markdown" or "json"
    
    Returns:
        Detailed design information
    
    Example Usage:
        - After searching: get_design_details(design_id="DAF123abc")
        - Check page count: useful before calling list_design_pages
    
    Error Handling:
        - Invalid design_id: Returns "Design not found" error
        - Suggests using search_designs to find valid design IDs
    """
    try:
        input_data = GetDesignInput(
            design_id=design_id,
            response_format=ResponseFormat(response_format)
        )
        
        # Make API call (mock)
        # In production: result = await make_api_request(f"/designs/{design_id}")
        
        mock_design = {
            "id": design_id,
            "title": "Sample Design",
            "design_type": "presentation",
            "owner": {"name": "User Name", "email": "user@example.com"},
            "thumbnail": {"url": "https://example.com/thumb.jpg"},
            "urls": {
                "edit_url": f"https://www.canva.com/design/{design_id}/edit",
                "view_url": f"https://www.canva.com/design/{design_id}/view"
            },
            "created_at": "2024-01-15T10:30:00Z",
            "updated_at": "2024-10-20T14:22:00Z",
            "page_count": 10
        }
        
        if input_data.response_format == ResponseFormat.JSON:
            return json.dumps(mock_design, indent=2)
        else:
            result = format_design_markdown(mock_design)
            if mock_design.get('page_count'):
                result += f"\n**Pages**: {mock_design['page_count']}\n"
            return result
    
    except Exception as e:
        return f"Error getting design details: {str(e)}\n\nTo resolve:\n- Verify the design_id is correct (format: DAFxxxxx)\n- Use search_designs to find valid design IDs\n- Check API credentials and permissions"

@mcp.tool()
async def get_design_content(
    design_id: str,
    pages: Optional[List[int]] = None,
    response_format: str = "markdown"
) -> str:
    """
    Extract text content from a Canva design.
    
    Use this tool to read the text content within a design. Useful for:
    - Reading template content before customizing
    - Extracting text for translation or editing
    - Reviewing document/presentation content
    
    Args:
        design_id: Unique design identifier
        pages: Optional list of page numbers (1-indexed) to retrieve. 
               If not specified, retrieves all pages. Example: [1, 2, 3]
        response_format: Output format - "markdown" or "json"
    
    Returns:
        Text content organized by page with rich text formatting preserved
    
    Example Usage:
        - Read all content: get_design_content(design_id="DAF123abc")
        - Read specific pages: get_design_content(design_id="DAF123abc", pages=[1, 3, 5])
        - Extract for translation: get_design_content, then translate text
    
    Error Handling:
        - Invalid page numbers: Returns error with valid page range
        - No text content: Returns "No text found" message
        - Suggests using get_design_details first to check page count
    """
    try:
        input_data = GetDesignContentInput(
            design_id=design_id,
            pages=pages,
            response_format=ResponseFormat(response_format)
        )
        
        # Make API call (mock)
        # In production: result = await make_api_request(
        #     f"/designs/{design_id}/content",
        #     params={"pages": pages} if pages else {}
        # )
        
        mock_content = {
            "pages": [
                {
                    "page_number": 1,
                    "text_elements": [
                        {"text": "Welcome to Our Company", "type": "heading"},
                        {"text": "We deliver exceptional results", "type": "body"}
                    ]
                }
            ]
        }
        
        if input_data.response_format == ResponseFormat.JSON:
            return json.dumps(mock_content, indent=2)
        else:
            result = f"# Content from Design {design_id}\n\n"
            for page in mock_content.get("pages", []):
                page_num = page.get("page_number", 0)
                result += f"## Page {page_num}\n\n"
                for element in page.get("text_elements", []):
                    result += f"- {element.get('text', '')}\n"
                result += "\n"
            return truncate_text(result)
    
    except Exception as e:
        return f"Error getting design content: {str(e)}\n\nTo resolve:\n- Verify design_id is correct\n- Check that page numbers are within valid range\n- Use get_design_details first to check page count\n- Some design types may not support content extraction"

@mcp.tool()
async def list_design_pages(
    design_id: str,
    offset: int = 0,
    limit: int = 20,
    response_format: str = "markdown"
) -> str:
    """
    List all pages in a Canva design (for presentations, multi-page documents, etc.).
    
    Use this tool to browse pages in multi-page designs. Each page includes:
    - Page number/index
    - Thumbnail image URL
    
    Useful for understanding design structure before editing or exporting specific pages.
    
    Args:
        design_id: Unique design identifier
        offset: Number of pages to skip (for pagination)
        limit: Maximum number of pages to return (1-100)
        response_format: Output format - "markdown" or "json"
    
    Returns:
        List of pages with thumbnails and page numbers
    
    Example Usage:
        - View all pages: list_design_pages(design_id="DAF123abc")
        - Paginate results: list_design_pages(design_id="DAF123abc", offset=20, limit=20)
        - Use before extracting content from specific pages
    
    Error Handling:
        - Design has no pages: Returns appropriate error message
        - Invalid offset/limit: Returns validation error with valid ranges
        - Not applicable to single-page designs (e.g., social media posts)
    """
    try:
        input_data = ListDesignPagesInput(
            design_id=design_id,
            offset=offset,
            limit=limit,
            response_format=ResponseFormat(response_format)
        )
        
        # Make API call (mock)
        # In production: result = await make_api_request(
        #     f"/designs/{design_id}/pages",
        #     params={"offset": offset, "limit": limit}
        # )
        
        mock_pages = [
            {
                "page_number": i + 1 + offset,
                "thumbnail": {"url": f"https://example.com/page{i+1}.jpg"}
            }
            for i in range(min(limit, 10))
        ]
        
        result = {
            "pages": mock_pages,
            "total": 10,
            "offset": offset,
            "limit": limit
        }
        
        if input_data.response_format == ResponseFormat.JSON:
            return json.dumps(result, indent=2)
        else:
            output = f"# Pages for Design {design_id}\n\n"
            output += f"Showing pages {offset + 1}-{offset + len(mock_pages)} of {result['total']}\n\n"
            for i, page in enumerate(result.get("pages", [])):
                output += format_page_markdown(page, offset + i)
            return truncate_text(output)
    
    except Exception as e:
        return f"Error listing pages: {str(e)}\n\nTo resolve:\n- Verify design_id is correct\n- Check offset/limit are within valid ranges\n- Use get_design_details first to verify design has pages\n- Some design types don't have pages (e.g., single-image designs)"

# Server setup
async def main():
    """Run the MCP server."""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await mcp.run(
            read_stream,
            write_stream,
            mcp.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())
