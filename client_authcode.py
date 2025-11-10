import asyncio
import json
import webbrowser
from fastmcp import Client
from urllib.parse import urlparse, parse_qs


async def main():
    print("🚀 Starting MCP client with Authorization Code Flow...")
    try:
        async with Client("http://0.0.0.0:8000/mcp/") as client:
            # List available tools
            print("📡 Connecting to server...")
            tools = await client.list_tools()
            tool_count = len(tools) if isinstance(tools, list) else len(tools.tools)
            print(f"✅ Connected! Found {tool_count} tools\n")

            # Check if user already has accounts
            print("🔍 Checking for existing accounts...")
            try:
                accounts_result = await client.call_tool("list_accounts", {})
                
                # Extract the content from CallToolResult
                if accounts_result.content and len(accounts_result.content) > 0:
                    account_list_text = accounts_result.content[0].text
                    account_list = json.loads(account_list_text)
                    
                    # Check if account_list is empty (could be a list or dict)
                    if isinstance(account_list, list):
                        has_accounts = len(account_list) > 0
                    else:
                        has_accounts = bool(account_list)
                else:
                    has_accounts = False
            except Exception as e:
                print(f"⚠️  Error checking accounts: {e}")
                has_accounts = False
            
            if not has_accounts:
                print("❌ No accounts found. Starting authentication...\n")
                
                # Start authentication
                print("🔄 Initiating authorization code flow...")
                auth_result = await client.call_tool("authenticate_account", {})
                auth_data = json.loads(auth_result.content[0].text)
                
                print("\n" + "="*70)
                print("📱 MICROSOFT AUTHENTICATION REQUIRED")
                print("="*70)
                print(f"\n🌐 Opening browser for authentication...")
                print(f"   If browser doesn't open, visit: {auth_data['auth_url']}")
                print(f"\n📍 You'll be redirected to: {auth_data['redirect_uri']}")
                print("="*70)
                
                # Open browser automatically
                webbrowser.open(auth_data['auth_url'])
                
                # Wait for user to paste the callback URL
                print("\n👉 After authenticating, you'll be redirected to the callback URL.")
                print("   Copy the ENTIRE redirect URL from your browser and paste it here:")
                callback_url = input("\nRedirect URL: ").strip()
                
                print(f"\n[DEBUG] Received URL: {callback_url}")
                
                # Parse the callback URL to extract code and state
                parsed = urlparse(callback_url)
                print(f"[DEBUG] Parsed scheme: {parsed.scheme}, netloc: {parsed.netloc}, path: {parsed.path}")
                print(f"[DEBUG] Query string: {parsed.query}")
                
                params = parse_qs(parsed.query)
                print(f"[DEBUG] Parsed params: {params}")
                
                auth_code = params.get('code', [None])[0]
                state = params.get('state', [None])[0]
                error = params.get('error', [None])[0]
                
                print(f"[DEBUG] code: {auth_code[:20] if auth_code else None}...")
                print(f"[DEBUG] state: {state[:20] if state else None}...")
                print(f"[DEBUG] error: {error}")
                
                if error:
                    print(f"\n❌ Authentication failed: {error}")
                    error_desc = params.get('error_description', [''])[0]
                    if error_desc:
                        print(f"   Description: {error_desc}")
                    return
                
                if not auth_code or not state:
                    print("\n❌ Invalid callback URL. Missing code or state parameter.")
                    print("Expected format: http://localhost:8000/callback?code=...&state=...")
                    return
                
                # Complete authentication
                print("\n🔄 Completing authentication...")
                print(f"[DEBUG] Calling complete_authentication with:")
                print(f"  - auth_code: {auth_code[:30]}...")
                print(f"  - state: {state[:30]}...")
                print(f"[DEBUG] Sending request to server at {client._base_url if hasattr(client, '_base_url') else 'unknown'}...")
                
                try:
                    print("[DEBUG] About to call tool...")
                    complete_result = await asyncio.wait_for(
                        client.call_tool(
                            "complete_authentication",
                            {
                                "auth_code": auth_code, 
                                "state": state
                            }
                        ),
                        timeout=30.0  # 30 second timeout
                    )
                    print("[DEBUG] Tool call returned!")
                    complete_data = json.loads(complete_result.content[0].text)
                    print(f"[DEBUG] Response data: {complete_data}")
                except asyncio.TimeoutError:
                    print("\n❌ Authentication timed out after 30 seconds")
                    print("   This might mean:")
                    print("   1. The server doesn't have MICROSOFT_MCP_CLIENT_SECRET set")
                    print("   2. There's a network issue")
                    print("   3. The Azure AD app configuration is incorrect")
                    print("\n   Check the server terminal for [TOOL] and [DEBUG AUTH] messages")
                    return
                except Exception as e:
                    print(f"\n❌ Error during authentication: {e}")
                    raise
                
                if complete_data.get("status") == "success":
                    print(f"✅ Authentication successful!")
                    print(f"   Username: {complete_data['username']}")
                    account_id = complete_data["account_id"]
                    username = complete_data["username"]
                else:
                    print(f"❌ Authentication failed: {complete_data.get('message')}")
                    return
            else:
                # Use existing account
                print(f"✅ Found {len(account_list) if isinstance(account_list, list) else 1} existing account(s)")
                account_data = account_list[0] if isinstance(account_list, list) else account_list
                account_id = account_data["account_id"]
                username = account_data["username"]
                print(f"   Using account: {username}\n")
            
            # Get emails
            print(f"📧 Retrieving emails for {username}...")
            emails_result = await client.call_tool("list_emails", {
                "account_id": account_id,
                "folder": "inbox",
                "limit": 5,
                "include_body": True
            })
            
            # The result is in content[0].text as a JSON string
            emails_text = emails_result.content[0].text
            emails_data = json.loads(emails_text)
            
            # Check if it's wrapped in a structure or is the direct list
            if isinstance(emails_data, dict):
                # Might be wrapped - look for common keys
                if 'value' in emails_data:
                    emails = emails_data['value']
                elif '@odata.etag' in emails_data:
                    # Single email object, wrap it in a list
                    emails = [emails_data]
                else:
                    # Unknown structure, try to find the list
                    print(f"[DEBUG] Unexpected dict structure. Keys: {list(emails_data.keys())}")
                    emails = [emails_data]
            elif isinstance(emails_data, list):
                emails = emails_data
            else:
                raise ValueError(f"Unexpected data type: {type(emails_data)}")
            
            print(f"\n📬 Latest {len(emails)} emails:")
            for i, email in enumerate(emails, 1):
                print(f"\n  {i}. Subject: {email.get('subject', 'No subject')}")
                if 'from' in email and 'emailAddress' in email['from']:
                    print(f"     From: {email['from']['emailAddress']['address']}")
                print(f"     Date: {email.get('receivedDateTime', 'Unknown')}")
                print(f"     Read: {'Yes' if email.get('isRead', False) else 'No'}")
                if email.get('hasAttachments'):
                    print(f"     📎 Has attachments")
                
                # Show email body if available
                if 'body' in email and 'content' in email['body']:
                    body_content = email['body']['content']
                    # Truncate long bodies
                    if len(body_content) > 500:
                        body_content = body_content[:500] + "..."
                    print(f"\n     📄 Body:\n     {body_content}\n")
            
            print("\n✅ Done!")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


asyncio.run(main())
