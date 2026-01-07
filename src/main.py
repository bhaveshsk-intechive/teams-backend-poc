# main.py
import uuid
from dotenv import load_dotenv

load_dotenv()

import asyncio
import re
import os
import logging

from microsoft_teams.apps import App, ActivityContext
from microsoft_teams.devtools import DevToolsPlugin

from microsoft_teams.api import MessageActivity, TypingActivityInput


# Logging
logging.basicConfig(level=logging.INFO)
logging.getLogger("microsoft_teams.a2a").setLevel(logging.DEBUG)

app = App(
    client_id=os.getenv("MS_TEAMS_CLIENT_ID"),
    client_secret=os.getenv("MS_TEAMS_CLIENT_SECRET"),
    tenant_id=os.getenv("MS_TEAMS_TENANT_ID"),
    plugins=[DevToolsPlugin()],
)


@app.on_message_pattern(re.compile(r"#api_inventory_agent"))
async def handle_api_inventory(ctx):
    user_query = ctx.activity.text.replace("#api_inventory_agent", "").strip()
    if not user_query:
        await ctx.send("Query needed after `#api_inventory_agent`.")
        return

    await ctx.send(f"Forwarding: **{user_query}**")
    await ctx.send("🤖 Calling ADK agent via A2A...")

    try:
        from src.agent_client import call_api_inventory_agent

        response = await call_api_inventory_agent(user_query)
        print(f"response: {response}")
        await ctx.send(f"🤖 Agent: {response}")
    except Exception as e:
        await ctx.send(f"❌ Error: {str(e)}")


@app.on_message_pattern(re.compile(r"hello|hi"))
async def handle_greeting(ctx: ActivityContext[MessageActivity]):
    # Direct access: from is ChannelAccount with .name
    user_name = getattr(ctx.activity.from_, "name", None) or "there"
    user_properties = getattr(ctx.activity.from_, "properties", None)

    print(f"user_name: {user_name}")
    print(f"user_properties: {user_properties}")

    await ctx.send(f"Hello {user_name}! How can I assist you today?")


def main():
    asyncio.run(app.start())


if __name__ == "__main__":
    main()


# @app.on_message_pattern(re.compile(r"hello|hi|greetings"))
# async def handle_greeting(ctx: ActivityContext[MessageActivity]) -> None:
#     """Handle greeting messages."""
#     await ctx.send("Hello! How can I assist you today?")
