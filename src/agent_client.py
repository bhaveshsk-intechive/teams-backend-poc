import uuid
from typing import AsyncGenerator
from httpx import AsyncClient
from a2a.types import AgentCard, Message, Part, Role, TextPart
from a2a.client import ClientFactory, Client
from a2a.client.card_resolver import A2ACardResolver
from a2a.client.client import ClientConfig


async def fetch_agent_card(base_url: str, card_url: str) -> AgentCard:
    """Fetch agent card from ADK server."""
    async with AsyncClient() as httpx_client:
        resolver = A2ACardResolver(httpx_client, base_url)
        return await resolver.get_agent_card(card_url)


async def call_api_inventory_agent(query: str, base_url: str = "http://localhost:8001", card_url: str = ".well-known/agent-card.json") -> str:
    """
    Call ADK agent via A2A.

    Args:
        query: User message
        base_url: ADK A2A server base (e.g., https://your-adk.com)
        card_url: Relative agent card path
    """
    try:
        # Fetch agent card
        agent_card = await fetch_agent_card(base_url=base_url, card_url=card_url)

        # Create A2A client
        client_config = ClientConfig()
        client: Client = ClientFactory(client_config).create(card=agent_card)

        # Build and send message
        message = Message(message_id=str(uuid.uuid4()), role=Role("user"), parts=[Part(root=TextPart(kind="text", text=query))], kind="message")

        # Stream response events
        # full_response = ""
        async for event in client.send_message(message):
            print(f"event: {event}")
            task, update = event

            # Get the last message from history which should be the agent's response
            if task.history:
                last_message = task.history[-1]
                if last_message.role == Role.agent:
                    for part in last_message.parts:
                        # Part is a RootModel, access the actual content via .root
                        actual_part = part.root if hasattr(part, "root") else part
                        if isinstance(actual_part, TextPart):
                            response_text = actual_part.text

        return response_text.strip()

    except Exception as e:
        raise RuntimeError(f"A2A call failed: {str(e)}")
