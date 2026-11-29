"""Petit client MCP : se connecte au serveur en stdio, liste les outils, en appelle un."""
import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(command=sys.executable, args=["-m", "server.mcp_server"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Outils disponibles :", [t.name for t in tools.tools])
            res = await session.call_tool("list_degraded_pools", {})
            for bloc in res.content:
                print("Pool dégradé :", bloc.text)


asyncio.run(main())
