"""
Tool execution handlers.

Each handler takes tool call arguments, executes the operation via WikiManager,
and returns the result in the format Claude expects.
"""


class ToolHandlers:
    """
    Dispatches tool calls to WikiManager methods.

    Each method returns a dict with the tool result for Claude's next turn.
    """

    def __init__(self, wiki_manager):
        self.wiki = wiki_manager

    async def dispatch(self, tool_name: str, tool_input: dict) -> dict:
        """Route a tool call to the appropriate handler."""
        raise NotImplementedError

    async def handle_read_index(self, params: dict) -> dict:
        """Handle read_index tool call."""
        raise NotImplementedError

    async def handle_search_wiki(self, params: dict) -> dict:
        """Handle search_wiki tool call."""
        raise NotImplementedError

    async def handle_read_page(self, params: dict) -> dict:
        """Handle read_page tool call."""
        raise NotImplementedError

    async def handle_create_page(self, params: dict) -> dict:
        """Handle create_page tool call. Validates content before writing."""
        raise NotImplementedError

    async def handle_update_page(self, params: dict) -> dict:
        """Handle update_page tool call. Validates content before writing."""
        raise NotImplementedError
