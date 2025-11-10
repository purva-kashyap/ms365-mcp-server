"""Complete flow: Authenticate and read emails"""
import asyncio
import json
import webbrowser
from fastmcp import Client
from urllib.parse import urlparse, parse_qs


async def main():
    print("🚀 Microsoft Email Reader - Complete Flow")
    print("=" * 70)
    
    try:
        async with Client("http://0.0.0.0:8000/mcp/") as client:
            print("\n📡 Connecting to server...")
            tools = await client.list_tools()
            tool_count = len(tools) if isinstance(tools, list) else len(tools.tools)
            print(f"✅ Connected! Found {tool_count} tools")
            
            # Check for existing accounts
            print("\n🔍 Checking for existing authentication...")
            accounts_result = await client.call_tool("list_accounts", {})
            
            # Check if content exists
            if not accounts_result.content or len(accounts_result.content) == 0:
                print("⚠️  No response from list_accounts")
                accounts = []
            else:
                accounts_data = json.loads(accounts_result.content[0].text)
                
                # Handle different response formats
                if isinstance(accounts_data, list):
                    accounts = accounts_data
                elif isinstance(accounts_data, dict):
                    accounts = accounts_data.get('accounts', [accounts_data])
                else:
                    accounts = []
            
            account_id = None
            username = None
            
            if accounts and len(accounts) > 0:
                # Use existing account
                account = accounts[0]
                if isinstance(account, dict):
                    account_id = account.get('account_id')
                    username = account.get('username')
                    print(f"✅ Using existing account: {username}")
                else:
                    print("⚠️  Found accounts but in unexpected format, re-authenticating...")
            
            if not account_id or not username:
                # Need to authenticate
                print("\n❌ No authenticated accounts found")
                print("\n🔐 Starting authentication flow...")
                
                # Get fresh auth URL
                auth_result = await client.call_tool("authenticate_account", {})
                auth_data = json.loads(auth_result.content[0].text)
                
                auth_url = auth_data['auth_url']
                state = auth_data['state']
                
                print("\n" + "="*70)
                print("📱 MICROSOFT AUTHENTICATION REQUIRED")
                print("="*70)
                print(f"\n🌐 Opening browser for authentication...")
                print(f"\n⚠️  IMPORTANT: After signing in, paste the URL within 10 minutes!")
                print("="*70)
                
                # Open browser
                webbrowser.open(auth_url)
                
                # Wait for callback URL
                print("\n👉 After authenticating, paste the ENTIRE redirect URL here:")
                print("   (Format: http://localhost:8000/callback?code=...)")
                callback_url = input("\nRedirect URL: ").strip()
                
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
                
                print(f"\n✅ Received authorization code")
                
                # Complete authentication
                print("🔄 Completing authentication...")
                complete_result = await asyncio.wait_for(
                    client.call_tool(
                        "complete_authentication",
                        {
                            "auth_code": auth_code,
                            "state": state_from_url
                        }
                    ),
                    timeout=30.0
                )
                
                complete_data = json.loads(complete_result.content[0].text)
                
                if complete_data.get('status') != 'success':
                    print(f"\n❌ Authentication failed: {complete_data}")
                    return
                
                username = complete_data['username']
                account_id = complete_data['account_id']
                print(f"✅ Authentication successful!")
                print(f"   Username: {username}")
            
            # Now read emails
            print(f"\n📧 Retrieving emails for {username}...")
            print("   Fetching latest 5 emails from inbox...")
            
            emails_result = await asyncio.wait_for(
                client.call_tool("list_emails", {
                    "account_id": account_id,
                    "folder": "inbox",
                    "limit": 5,
                    "include_body": True
                }),
                timeout=30.0
            )
            
            emails_data = json.loads(emails_result.content[0].text)
            
            # Handle different response formats
            if isinstance(emails_data, dict) and 'value' in emails_data:
                emails = emails_data['value']
            elif isinstance(emails_data, list):
                emails = emails_data
            else:
                emails = []
            
            if not emails:
                print("\n📭 No emails found in inbox")
                return
            
            print(f"\n📬 Found {len(emails)} email(s):")
            print("=" * 70)
            
            for i, email in enumerate(emails, 1):
                print(f"\n📩 Email {i}:")
                print(f"   Subject: {email.get('subject', 'No subject')}")
                
                if 'from' in email and 'emailAddress' in email['from']:
                    print(f"   From: {email['from']['emailAddress'].get('name', 'Unknown')} <{email['from']['emailAddress'].get('address', 'unknown')}>")
                
                print(f"   Date: {email.get('receivedDateTime', 'Unknown')}")
                print(f"   Read: {'✓ Yes' if email.get('isRead', False) else '✗ No'}")
                
                if email.get('hasAttachments'):
                    print(f"   📎 Has attachments")
                
                # Show email body preview
                if 'body' in email and 'content' in email['body']:
                    body_content = email['body']['content']
                    # Remove HTML tags for cleaner display (simple approach)
                    import re
                    body_text = re.sub('<[^<]+?>', '', body_content)
                    body_text = body_text.strip()
                    
                    # Truncate if too long
                    if len(body_text) > 200:
                        body_text = body_text[:200] + "..."
                    
                    if body_text:
                        print(f"\n   Preview:")
                        # Indent each line
                        for line in body_text.split('\n')[:5]:  # Max 5 lines
                            if line.strip():
                                print(f"   {line.strip()}")
                
                print("-" * 70)
            
            print("\n✅ Done! Your Microsoft MCP server is working correctly!")
            print(f"\n💡 Your authentication is cached. Next time you can skip the browser login!")
            
    except asyncio.TimeoutError:
        print("\n❌ Request timed out")
        print("   Make sure the server is running with the correct environment variables")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
