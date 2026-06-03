"""
Agent — orchestrates the AI interaction lifecycle.

Assembles context, calls Claude, executes wiki tool calls, returns response.
"""


class Agent:
    """
    Orchestrates user message → Claude → wiki operations → user reply.

    Responsibilities:
    - Build context: system prompt + wiki index + recent log + conversation history
    - Call ClaudeClient.chat() with tools
    - Execute tool calls via WikiManager
    - Build response with memory update summary
    """

    def __init__(self, claude_client, wiki_manager):
        self.claude = claude_client
        self.wiki = wiki_manager

    async def process_message(self, message: str, session: dict) -> dict:
        """
        Process a user message end-to-end.

        Args:
            message: User's raw text message
            session: Session dict with id, history, context snapshot

        Returns:
            {
                "reply": "AI response text",
                "memory_updates": [
                    {
                        "action": "created" | "updated" | "rejected",
                        "type": "fact" | "todo" | "event" | "preference" | "person",
                        "title": "...",
                        "summary": "..."
                    }
                ]
            }
        """
        raise NotImplementedError

    def _build_system_prompt(self) -> str:
        """Assemble the full system prompt (static rules + dynamic context)."""
        raise NotImplementedError
