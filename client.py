import asyncio
import os
from dotenv import load_dotenv
from pydantic_ai import Agent
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.providers.google import GoogleProvider
from pydantic_ai.mcp import MCPServerStreamableHTTP

load_dotenv()

# Use the correct provider and model name for 2025
provider = GoogleProvider(api_key=os.getenv("genai_api"))
model = GoogleModel('gemini-2.5-pro', provider=provider)

# Initialize MCP server and Agent
server = MCPServerStreamableHTTP('http://127.0.0.1:8000/mcp')  
agent = Agent(model, toolsets=[server])  

async def main():
    # 1. Start the server connection and check available tools
    async with server:
        dir_resource = await server.read_resource("dir://testingImage")
        
        prompt = (
            f"Directory Listing:\n{dir_resource}\n\n"
            "Please analyze the image 'test.png' from the list above. "
            "Use your tools to read it and describe what you see."
        )
        
        result = await agent.run(prompt)

        print(f"Agent Output: {result.data}") 

if __name__ == "__main__":
    asyncio.run(main())
