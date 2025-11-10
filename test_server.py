"""Simple test to check if server is responding"""
import asyncio
from fastmcp import Client


async def main():
    print("🔍 Testing server connection...")
    try:
        async with Client("http://0.0.0.0:8000/mcp/") as client:
            print("✅ Connected to server!")
            
            # List tools
            tools = await client.list_tools()
            tool_count = len(tools) if isinstance(tools, list) else len(tools.tools)
            print(f"✅ Found {tool_count} tools:")
            
            if hasattr(tools, 'tools'):
                for tool in tools.tools:
                    print(f"   - {tool.name}")
            else:
                for tool in tools:
                    print(f"   - {tool.name if hasattr(tool, 'name') else tool}")
            
            print("\n✅ Server is working correctly!")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
