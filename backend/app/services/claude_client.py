"""
Claude API Client — wraps Anthropic SDK with tool-use loop.

Sends conversation to Claude, handles tool calls, returns final response.
"""


class ClaudeClient:
    """
    Wraps Anthropic Claude API with tool definitions and tool-use loop.

    Responsibilities:
    - Send messages + system prompt + tools to Claude
    - Execute tool calls and feed results back to Claude
    - Handle retries, timeouts, and error responses
    - Prompt caching: set cache breakpoints on static system prompt parts
    """

    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514"):
        self.api_key = api_key
        self.model = model

    async def chat(self,
                   system_prompt: str,
                   messages: list[dict],
                   tools: list[dict],
                   max_tool_rounds: int = 5) -> dict:
        """
        Send conversation to Claude.

        Args:
            system_prompt: Full system prompt (static + dynamic parts)
            messages: Conversation history in Anthropic format
            tools: Tool definitions
            max_tool_rounds: Max tool-use loop iterations

        Returns:
            {
                "text": "final AI reply to user",
                "tool_calls": [...],  # all tool calls made
            }

        Tool-use loop:
            1. Send messages + tools to Claude
            2. If Claude returns tool_calls, execute them, add results, loop
            3. If Claude returns text, return as final
            4. If loop exceeds max_tool_rounds, log warn and return partial
        """
        raise NotImplementedError
