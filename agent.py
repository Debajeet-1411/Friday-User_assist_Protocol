from dotenv import load_dotenv

from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions, ChatContext
from livekit.plugins import noise_cancellation
from livekit.plugins import google
from prompts import AGENT_INSTRUCTION, SESSION_INSTRUCTION
from tools import REGISTERED_TOOLS
from mem0 import AsyncMemoryClient
from mcp_client import MCPServerSse
from mcp_client.agent_tools import MCPToolsIntegration
import os
import json
import logging

load_dotenv()

logging.getLogger("livekit.plugins.google").setLevel(logging.ERROR)


class Assistant(Agent):
    def __init__(self, chat_ctx=None, extra_tools=None) -> None:
        all_tools = list(REGISTERED_TOOLS)
        if extra_tools:
            all_tools = all_tools + list(extra_tools)

        super().__init__(
            instructions=AGENT_INSTRUCTION,
            llm=google.beta.realtime.RealtimeModel(
                voice="Aoede",
                temperature=0.8,
            ),
            tools=all_tools,
            chat_ctx=chat_ctx,
            min_endpointing_delay=0.5,
            max_endpointing_delay=1.2,
        )


async def entrypoint(ctx: agents.JobContext):

    async def shutdown_hook(chat_ctx: ChatContext, mem0: AsyncMemoryClient, memory_str: str):
        logging.info("Shutting down, saving chat context to memory...")

        messages_formatted = []
        for item in chat_ctx.items:
            if isinstance(item.content, list):
                content_str = ''.join(str(x) if isinstance(x, str) else getattr(x, 'text', '') for x in item.content)
            else:
                content_str = str(item.content)
            if memory_str and memory_str in content_str:
                continue
            if str(item.role).lower() in ['user', 'assistant']:
                messages_formatted.append({
                    "role": str(item.role).lower(),
                    "content": content_str.strip()
                })

        logging.info(f"Formatted messages to add to memory: {messages_formatted}")
        await mem0.add(messages_formatted, user_id="Debajeet")
        logging.info("Chat context saved to memory.")

    # ── mem0: load persistent memory ──
    mem0 = AsyncMemoryClient()
    user_name = 'Debajeet'

    response = await mem0.get_all(filters={"user_id": user_name})
    initial_ctx = ChatContext()
    memory_str = ''

    if isinstance(response, dict):
        results = response.get("results", [])
    elif isinstance(response, list):
        results = response
    else:
        results = []

    if results:
        memories = []
        for result in results:
            if isinstance(result, dict):
                memories.append({
                    "memory": result.get("memory"),
                    "updated_at": result.get("updated_at") or result.get("created_at")
                })
            else:
                memories.append({"memory": str(result), "updated_at": None})

        memory_str = json.dumps(memories)
        logging.info(f"Memories loaded: {memory_str[:200]}...")
        initial_ctx.add_message(
            role="assistant",
            content=f"The user's name is {user_name}, and this is relevant context about him: {memory_str}."
        )

    # ── MCP: fetch tools BEFORE creating the agent ──
    # This ensures all tools are passed into Assistant.__init__ and the
    # Google Realtime model receives them before the session starts.
    mcp_server = MCPServerSse(
        params={"url": os.environ.get("N8N_MCP_SERVER_URL")},
        cache_tools_list=True,
        name="SSE MCP Server"
    )

    mcp_tools = []
    try:
        mcp_tools = await MCPToolsIntegration.prepare_dynamic_tools(
            mcp_servers=[mcp_server],
            auto_connect=True,
        )
        logging.info(f"[Friday] Loaded {len(mcp_tools)} MCP tools")
    except Exception as e:
        logging.warning(f"[Friday] MCP tools failed to load (continuing without): {e}")

    # Create agent with all tools in constructor (required for mutable_tools=False Realtime API)
    agent = Assistant(chat_ctx=initial_ctx, extra_tools=mcp_tools)
    logging.info(f"[Friday] Agent ready with {len(agent.tools)} total tools")

    session = AgentSession()

    @session.on("error")
    def on_error(err: Exception):
        logging.error(f"[Friday] Session recovered from error: {err}")
        # Failsafe: Disconnect the room gracefully. The frontend UI will automatically reconnect in 1 second, reviving the session seamlessly without crashing the backend!
        if ctx.room.isconnected():
            asyncio.create_task(ctx.room.disconnect())

    await session.start(
        room=ctx.room,
        agent=agent,
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    await ctx.connect()

    await session.generate_reply(
        instructions=SESSION_INSTRUCTION,
    )

    ctx.add_shutdown_callback(lambda: shutdown_hook(agent.chat_ctx, mem0, memory_str))


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))