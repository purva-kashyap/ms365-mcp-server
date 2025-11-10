"""Interactive authentication with fresh URL"""
import asyncio
import json
import webbrowser
from fastmcp import Client
from urllib.parse import urlparse, parse_qs


async def main():
    print("🚀 Starting fresh authentication...")
    
    try:
        async with Client("http://0.0.0.0:8000/mcp/") as client:
            print("📡 Connecting to server...")
            
            # Get a FRESH auth URL
            print("\n🔄 Getting authentication URL...")
            auth_result = await client.call_tool("authenticate_account", {})
            auth_data = json.loads(auth_result.content[0].text)
            
            auth_url = auth_data['auth_url']
            state = auth_data['state']
            
            print("\n" + "="*70)
            print("📱 MICROSOFT AUTHENTICATION")
            print("="*70)
            print(f"\n🌐 Opening browser...")
            print(f"\n⚠️  IMPORTANT: After you sign in, you have ~10 minutes to paste the URL!")
            print("="*70)
            
            # Open browser
            webbrowser.open(auth_url)
            
            # Wait for callback URL
            print("\n👉 After signing in, paste the ENTIRE redirect URL here:")
            print("   (It will start with http://localhost:8000/callback?code=...)")
            print()
            callback_url = input("Redirect URL: ").strip()
            
            # Parse URL
            parsed = urlparse(callback_url)
            params = parse_qs(parsed.query)
            
            auth_code = params.get('code', [None])[0]
            state_from_url = params.get('state', [None])[0]
            error = params.get('error', [None])[0]
            
            if error:
                print(f"\n❌ Authentication failed: {error}")
                error_desc = params.get('error_description', [''])[0]
                if error_desc:
                    print(f"   Description: {error_desc}")
                return
            
            if not auth_code or not state_from_url:
                print("\n❌ Invalid callback URL")
                return
            
            print(f"\n✅ Parsed callback URL")
            print(f"   Code: {auth_code[:30]}...")
            print(f"   State: {state_from_url[:30]}...")
            
            # Complete authentication
            print("\n🔄 Completing authentication...")
            result = await client.call_tool(
                "complete_authentication",
                {
                    "auth_code": auth_code,
                    "state": state_from_url
                }
            )
            
            data = json.loads(result.content[0].text)
            
            if data.get('status') == 'success':
                print(f"\n✅ Authentication successful!")
                print(f"   Username: {data['username']}")
                print(f"   Account ID: {data['account_id']}")
                print("\n🎉 You can now use test_emails.py to read your emails!")
            else:
                print(f"\n❌ Authentication failed: {data}")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
