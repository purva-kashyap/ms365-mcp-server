"""Check what permissions/scopes were granted"""
import asyncio
import json
from fastmcp import Client


async def main():
    print("🔍 Checking token permissions...")
    
    try:
        async with Client("http://0.0.0.0:8001/mcp/") as client:
            # Check accounts
            accounts_result = await client.call_tool("list_accounts", {})
            
            if not accounts_result.content or len(accounts_result.content) == 0:
                print("❌ No authenticated accounts found")
                print("\n💡 Run auto_flow.py first to authenticate")
                return
            
            accounts = json.loads(accounts_result.content[0].text)
            
            if not accounts:
                print("❌ No authenticated accounts")
                return
            
            account = accounts[0] if isinstance(accounts, list) else accounts
            account_id = account.get('account_id') if isinstance(account, dict) else None
            username = account.get('username') if isinstance(account, dict) else None
            
            print(f"✅ Found account: {username}")
            print(f"   Account ID: {account_id}")
            
            # Try to get user profile (this uses a basic permission)
            print("\n🧪 Testing permissions...")
            print("\n1️⃣ Testing User.Read (get profile)...")
            try:
                profile_result = await client.call_tool("get_user_profile", {
                    "account_id": account_id
                })
                profile = json.loads(profile_result.content[0].text)
                print(f"   ✅ User.Read works!")
                print(f"   Display Name: {profile.get('displayName')}")
                print(f"   Email: {profile.get('mail') or profile.get('userPrincipalName')}")
            except Exception as e:
                print(f"   ❌ User.Read failed: {e}")
            
            # Try to list emails
            print("\n2️⃣ Testing Mail.Read (list emails)...")
            try:
                emails_result = await client.call_tool("list_emails", {
                    "account_id": account_id,
                    "folder": "inbox",
                    "limit": 1,
                    "include_body": False
                })
                emails = json.loads(emails_result.content[0].text)
                print(f"   ✅ Mail.Read works!")
                print(f"   Found emails in inbox")
            except Exception as e:
                error_msg = str(e)
                if "401" in error_msg or "Unauthorized" in error_msg:
                    print(f"   ❌ Mail.Read NOT granted!")
                    print(f"\n   This means the Azure AD app doesn't have Mail.Read permission.")
                    print(f"\n   📋 To fix this:")
                    print(f"   1. Go to Azure Portal → App Registrations")
                    print(f"   2. Find your app: {username.split('@')[0] if username else 'your-app'}")
                    print(f"   3. Go to 'API permissions'")
                    print(f"   4. Click 'Add a permission' → Microsoft Graph → Delegated permissions")
                    print(f"   5. Search for and add: Mail.Read")
                    print(f"   6. Click 'Grant admin consent' button")
                    print(f"   7. Delete token cache: rm ~/.microsoft_mcp_token_cache.json")
                    print(f"   8. Re-authenticate with auto_flow.py")
                else:
                    print(f"   ❌ Mail.Read failed: {e}")
            
            print("\n" + "="*70)
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
