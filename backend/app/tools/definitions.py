"""
Claude tool definitions.

Defines the 5 tools Claude can use to interact with the wiki.
These are sent to Claude API as part of the system configuration.
"""

# Tool definitions in Anthropic API format
TOOLS = [
    {
        "name": "read_index",
        "description": (
            "Read the wiki index to see what knowledge exists. "
            "Always call this first when answering a query or before creating new pages. "
            "Returns a summary by type when the wiki has more than 50 pages; "
            "use full=true to get the complete index."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "type": {
                    "type": "string",
                    "enum": ["fact", "todo", "event", "preference", "person"],
                    "description": "Filter index to a specific page type."
                },
                "full": {
                    "type": "boolean",
                    "description": "Return full index (default: summary for >50 pages)."
                }
            }
        }
    },
    {
        "name": "search_wiki",
        "description": (
            "Search wiki pages by keyword. Matches filenames (weight 3), "
            "frontmatter tags and title (weight 2), and body first paragraph (weight 1). "
            "Uses jieba for Chinese word segmentation. "
            "Always search before creating to avoid duplicates."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search keywords."
                },
                "types": {
                    "type": "array",
                    "items": {
                        "type": "string",
                        "enum": ["fact", "todo", "event", "preference", "person"]
                    },
                    "description": "Filter by page types."
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "read_page",
        "description": "Read the full content of a specific wiki page by its file path.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Path relative to wiki/ directory, e.g., 'facts/dog-max.md'."
                }
            },
            "required": ["path"]
        }
    },
    {
        "name": "create_page",
        "description": (
            "Create a new wiki page. The backend will auto-assign an id. "
            "Content must be complete Markdown with YAML frontmatter. "
            "Server-side validation will reject sensitive content."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "type": {
                    "type": "string",
                    "enum": ["fact", "todo", "event", "preference", "person"]
                },
                "title": {
                    "type": "string",
                    "description": "Descriptive page title (used in filenames and index)."
                },
                "content": {
                    "type": "string",
                    "description": "Full page content in Markdown, including YAML frontmatter."
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Tags for categorization and search."
                }
            },
            "required": ["type", "title", "content", "tags"]
        }
    },
    {
        "name": "update_page",
        "description": (
            "Update an existing wiki page by its id. Provide the FULL new content "
            "(not a diff) including updated frontmatter. "
            "Server-side validation will reject sensitive content."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "id": {
                    "type": "string",
                    "description": "The page's unique id (from frontmatter)."
                },
                "content": {
                    "type": "string",
                    "description": "Complete new page content in Markdown, with updated frontmatter."
                },
                "reason": {
                    "type": "string",
                    "description": "Brief reason for the update (logged in wiki/log.md)."
                }
            },
            "required": ["id", "content", "reason"]
        }
    }
]
