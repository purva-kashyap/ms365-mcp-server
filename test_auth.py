"""Test authentication with hardcoded callback URL"""
import asyncio
import json
from fastmcp import Client
from urllib.parse import urlparse, parse_qs


# PASTE YOUR CALLBACK URL HERE:
CALLBACK_URL = "http://localhost:8000/callback?code=1.AW8BCvQxClqXBkKmPNBEmKSuVgSZN8fzc-FPtPXusZerHs_nAZBvAQ.AgABBAIAAABlMNzVhAPUTrARzfQjWPtKAwDs_wUA9P88WVq0Z-GCqGYpVCtrlVdvl2J_dngpV2Sf5YZbzoiNvaVHhlQrPDMz7NwnRlm19r92r2Z0g8JgY_INosAIdt-zbkHQhY_qHRhcVH9BIXrSyueB_dgSpevbYv-pHkjUZ7r9r0SIOgY0V1SWxALsGXYqcVxHxJI5TYAmxEdbHC-cC7DQ52RGJiK0UoAAECyQ0vPKAGQWyoaXjrv4qUQSkgVXyVpWb0mWEA8mG2vAkYPerf7JxeXNHcW2dqRhx54j-y0bhcIKmhKf2sKxObJMxFdKsHus6E9DANIFJ9FPg11zjCuBPpiMhyweNzgpdsMnfGpcO0wiAkab9ptoslMsnd9HKGuvOJHeK32O2fZwKg0TItcDX3BtdwASI00toI99E7kcXDJ_8YjGXAj3gmRAswQ1mu_aCNHLa9z5Fj3EztesbrDSe-Qg77-YBIyzXSh6Gt6UzRyQPNokqRv8jvXY7GtlY_GOzBY2Vu-kidl-kw2x9VP7FL5RKmRlZe0sXDYNyq10qADjJ9Z4371UvdjDIGKHw985rdz0O_puT2R87CFzNUfU_7A4y9iRjhd2j0MQdcdQSu0zgKZwuPbKyHIKynZE26-GUwuZO8uCPPrYOwo3p4Ay8LD0fCIZ8m-XRwM_OslD8nxFxBimpks5Ienm2CL2MQ43NbBBh8u-bgj5AUxcoocqRC7H5zVBagyo0_gp5IIymrEQP9aDtlQMlBu6IPnccaN7kMbZqENRwloXCSQ--Gm5FLQD-dyCQHdqgCFpElmlt05LZ8SCkz6LWN50GGF_6Loo8LrOdUJD_9RcX8Svj7udV5-YijPONpC_5EO-3rN43nVU9pAR1c7t1-8Czo50h10CeUlM8IFODKJRZVZ1NPP57pLTWB-dRzRxYWqS4-ijzKY2hiInFyDkodqjL40wzdAhvihqKq8q5Bx1R74gEGnd09Ul6oaWi36xPbdKTHh7n635_OCiq71-epFZmcpxgsnWteS2O_htg_s49rQjO_ZTqEFcBfJ430dDGryrQCHMSdfVNCYi0HhKebSWPuKe6hgwhXsTi4Sb4o1OLUTr6GpYIcKzjSCFUnEPCf9P4RHkYFnxPAIOURlRXf1Xc546HJwDVZMgLTod2W9pR8OU8GHpX0_SvQrloYmWuAwcFPmJxXUPxLrnT8zPmENS_9--dySNWS9_E2OuyhH_deLrUNNhFVOHcVWturJkdXndUGW1ptyL5_ZjtqNcltnQCejH5B_PtR93KtOiuZD9PEOBYifmTvXp0qGHEg_7rKN3gz_VyH-wXqlEvB3GlshOTYyz55RDreWToh5_RUyesZGtSnVahUUINqLYKMWitlBdIdTaf7vTZaWSAJteMPy44jz1BJ7iFhULI5JT3IxECauPOojRJK0XPL2E1TwGvda6TlPfxRW349aYu4CbkAPhs7WQyYaqoZF0D9wwov81Jb0&state=ppS5lTIDG8GoxY42uoooH1a5HFEDxuBUZXEdMcf4lUs&session_state=00a82ec9-d83f-30b9-d6c2-e731a60bec2e"


async def main():
    print("🚀 Testing authentication completion...")
    
    # Parse the callback URL
    parsed = urlparse(CALLBACK_URL)
    params = parse_qs(parsed.query)
    
    auth_code = params.get('code', [None])[0]
    state = params.get('state', [None])[0]
    
    if not auth_code or not state:
        print("❌ Invalid callback URL")
        return
    
    print(f"✅ Parsed callback URL:")
    print(f"   Code: {auth_code[:30]}...")
    print(f"   State: {state[:30]}...")
    
    try:
        async with Client("http://0.0.0.0:8000/mcp/") as client:
            print("\n📡 Connecting to server...")
            tools = await client.list_tools()
            tool_count = len(tools) if isinstance(tools, list) else len(tools.tools)
            print(f"✅ Connected! Found {tool_count} tools\n")
            
            print("🔄 Calling complete_authentication...")
            result = await asyncio.wait_for(
                client.call_tool(
                    "complete_authentication",
                    {
                        "auth_code": auth_code,
                        "state": state
                    }
                ),
                timeout=30.0
            )
            
            print("✅ Tool call completed!")
            data = json.loads(result.content[0].text)
            print(f"   Response: {data}")
            
    except asyncio.TimeoutError:
        print("\n❌ Request timed out after 30 seconds")
        print("   Check server logs for [TOOL] and [DEBUG AUTH] messages")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
