import asyncio
import os
from dotenv import load_dotenv

from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.mcp import MCPServerStreamableHTTP

# ----------------------------
# ENV SETUP
# ----------------------------
load_dotenv()

openai_api_key = os.getenv("openai_api")
if not openai_api_key:
    raise RuntimeError("OPENAI_API_KEY not set")

# ----------------------------
# MODEL + PROVIDER
# ----------------------------
model = OpenAIChatModel(
    "gpt-5",
    provider=OpenAIProvider(api_key=openai_api_key)
)

# ----------------------------
# MCP SERVER
# ----------------------------
server = MCPServerStreamableHTTP(
    "http://127.0.0.1:8000/mcp"
)

# ----------------------------
# AGENT
# ----------------------------
agent = Agent(
    model=model,
    toolsets=[server],
    system_prompt=(
        "You are a trusted invoice processing agent.\n\n"
        "You MUST follow this pipeline using MCP tools ONLY:\n"
        "1. parse_invoice_input\n"
        "2. fill_invoice_template\n"
        "3. validate_invoice\n"
        "4. render_invoice\n\n"
        "STRICT RULES:\n"
        "- Do not invent prices, totals, or dates\n"
        "- Do not change invoice layout or schema\n"
        "- Do not skip validation\n"
        "- Final output MUST be the rendered invoice path\n"
    ),
)

# ----------------------------
# MAIN FLOW
# ----------------------------
async def main():
    async with server:
        user_input = (
            "Invoice for accommodation from June 5 to June 8, "
            "3 nights at ₱3,500 per night. "
            "₱2,000 already paid. Balance due June 5."
        )

        template_id = "digital_invoice_v1"

        prompt = f"""
Create a trusted digital invoice using template "{template_id}".

User Input:
{user_input}

Follow the MCP invoice pipeline strictly.
"""

        result = await agent.run(prompt)

        print("\n===== FINAL RESULT =====\n")
        print(result.data)


# ----------------------------
# ENTRYPOINT
# ----------------------------
if __name__ == "__main__":
    asyncio.run(main())
