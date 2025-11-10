"""Complete flow with automatic callback handling"""
import asyncio
import json
import webbrowser
from fastmcp import Client
from urllib.parse import urlparse, parse_qs
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading


# Global variable to store the callback URL
callback_data = {"url": None, "ready": threading.Event()}


class CallbackHandler(BaseHTTPRequestHandler):
    """HTTP handler to capture the OAuth callback"""
    
    def do_GET(self):
        """Handle GET request from OAuth redirect"""
        # Store the full URL
        callback_data["url"] = self.path
        
        # Send response to browser
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        
        html = """
        <html>
        <head><title>Authentication Successful</title></head>
        <body style="font-family: Arial; text-align: center; padding: 50px;">
            <h1>✅ Authentication Successful!</h1>
            <p>You can close this window and return to the terminal.</p>
        </body>
        </html>
        """
        self.wfile.write(html.encode())
        
        # Signal that we got the callback
        callback_data["ready"].set()
    
    def log_message(self, format, *args):
        """Suppress server log messages"""
        pass


def start_callback_server():
    """Start HTTP server to listen for OAuth callback"""
    server = HTTPServer(('localhost', 8000), CallbackHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


async def main():
    print("🚀 Microsoft Email Reader - Automatic Flow")
    print("=" * 70)
    
    try:
        async with Client("http://0.0.0.0:8001/mcp/") as client:  # Note: Using port 8001 for MCP server
            print("\n📡 Connecting to server...")
            tools = await client.list_tools()
            tool_count = len(tools) if isinstance(tools, list) else len(tools.tools)
            print(f"✅ Connected! Found {tool_count} tools")
            
            # Check for existing accounts
            print("\n🔍 Checking for existing authentication...")
            accounts_result = await client.call_tool("list_accounts", {})
            
            # Check if content exists
            if not accounts_result.content or len(accounts_result.content) == 0:
                accounts = []
            else:
                accounts_data = json.loads(accounts_result.content[0].text)
                
                if isinstance(accounts_data, list):
                    accounts = accounts_data
                elif isinstance(accounts_data, dict):
                    accounts = accounts_data.get('accounts', [accounts_data])
                else:
                    accounts = []
            
            account_id = None
            username = None
            
            if accounts and len(accounts) > 0:
                account = accounts[0]
                if isinstance(account, dict):
                    account_id = account.get('account_id')
                    username = account.get('username')
                    print(f"✅ Using existing account: {username}")
            
            if not account_id or not username:
                print("\n❌ No authenticated accounts found")
                print("\n🔐 Starting authentication flow...")
                
                # Start callback server
                print("🌐 Starting local callback server on port 8000...")
                server = start_callback_server()
                
                try:
                    # Get fresh auth URL
                    auth_result = await client.call_tool("authenticate_account", {})
                    auth_data = json.loads(auth_result.content[0].text)
                    
                    auth_url = auth_data['auth_url']
                    
                    print("\n" + "="*70)
                    print("📱 MICROSOFT AUTHENTICATION")
                    print("="*70)
                    print(f"\n🌐 Opening browser for authentication...")
                    print(f"   After signing in, the browser will show 'Authentication Successful'")
                    print(f"   The callback will be captured automatically!")
                    print("="*70)
                    
                    # Open browser
                    webbrowser.open(auth_url)
                    
                    # Wait for callback (with timeout)
                    print("\n⏳ Waiting for authentication callback...")
                    if not callback_data["ready"].wait(timeout=300):  # 5 minute timeout
                        print("\n❌ Timeout waiting for authentication")
                        return
                    
                    print("✅ Received callback!")
                    
                    # Parse the callback URL
                    parsed = urlparse(callback_data["url"])
                    params = parse_qs(parsed.query)
                    
                    auth_code = params.get('code', [None])[0]
                    state_from_url = params.get('state', [None])[0]
                    error = params.get('error', [None])[0]
                    
                    if error:
                        print(f"\n❌ Authentication failed: {error}")
                        return
                    
                    if not auth_code:
                        print("\n❌ No authorization code received")
                        return
                    
                    # Complete authentication immediately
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
                
                finally:
                    # Shutdown callback server
                    server.shutdown()
            
            # Now read emails
            print(f"\n📧 Retrieving emails for {username}...")
            print(f"   Account ID: {account_id}")
            
            try:
                emails_result = await asyncio.wait_for(
                    client.call_tool("list_emails", {
                        "account_id": account_id,
                        "folder": "inbox",
                        "limit": 5,
                        "include_body": True
                    }),
                    timeout=30.0
                )
                
                print(f"\n[DEBUG] Raw result: {emails_result}")
                print(f"[DEBUG] Content length: {len(emails_result.content)}")
                if emails_result.content:
                    print(f"[DEBUG] Content[0]: {emails_result.content[0]}")
                
                emails_data = json.loads(emails_result.content[0].text)
                
                print(f"[DEBUG] Parsed emails_data type: {type(emails_data)}")
                print(f"[DEBUG] Parsed emails_data: {emails_data}")
                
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
                
                print(f"[DEBUG] Emails list length: {len(emails)}")
                
                if not emails:
                    print("\n📭 No emails found in inbox")
                    return
            except Exception as e:
                print(f"\n❌ Error retrieving emails: {e}")
                print(f"   Error type: {type(e)}")
                import traceback
                traceback.print_exc()
                return
            
            print(f"\n📬 Latest {len(emails)} emails:")
            print("=" * 70)
            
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
            
            print("\n✅ Done! Your Microsoft MCP server is working correctly!")
            
    except asyncio.TimeoutError:
        print("\n❌ Request timed out")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
