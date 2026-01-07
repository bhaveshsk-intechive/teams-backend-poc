# main.py
import uuid
from dotenv import load_dotenv

load_dotenv()

import asyncio
import re
import os
import logging

from microsoft_teams.apps import App
from microsoft_teams.devtools import DevToolsPlugin

# from src.agent_client import call_api_inventory_agent  # ✅ Uses Teams client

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


def main():
    asyncio.run(app.start())


if __name__ == "__main__":
    main()
