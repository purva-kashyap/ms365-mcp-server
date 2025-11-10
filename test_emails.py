"""Test reading emails with authenticated account"""
import asyncio
import json
from fastmcp import Client


async def main():
    print("🚀 Testing email reading...")
    
    try:
        async with Client("http://0.0.0.0:8000/mcp/") as client:
            print("📡 Connecting to server...")
            
            # List accounts
            print("\n🔍 Checking for authenticated accounts...")
            accounts_result = await client.call_tool("list_accounts", {})
            accounts_data = json.loads(accounts_result.content[0].text)
            
            # Handle different response formats
            if isinstance(accounts_data, list):
                accounts = accounts_data
            elif isinstance(accounts_data, dict):
                accounts = accounts_data.get('accounts', [accounts_data])
            else:
                print(f"❌ Unexpected accounts format: {type(accounts_data)}")
                return
            
            if not accounts:
                print("❌ No authenticated accounts found")
                return
            
            print(f"✅ Found {len(accounts)} account(s):")
            for acc in accounts:
                if isinstance(acc, dict):
                    print(f"   - {acc.get('username', 'unknown')} (ID: {acc.get('account_id', 'unknown')})")
                else:
                    print(f"   - {acc}")
            
            # Use the first account
            account = accounts[0]
            if isinstance(account, dict):
                account_id = account.get('account_id')
                username = account.get('username')
            else:
                print(f"❌ Unexpected account format: {account}")
                return
            
            print(f"\n📧 Retrieving emails for {username}...")
            emails_result = await client.call_tool("list_emails", {
                "account_id": account_id,
                "folder": "inbox",
                "limit": 5,
                "include_body": False  # Don't include body for faster response
            })
            
            emails = json.loads(emails_result.content[0].text)
            
            if isinstance(emails, dict) and 'value' in emails:
                emails = emails['value']
            
            print(f"\n📬 Latest {len(emails)} emails:")
            for i, email in enumerate(emails, 1):
                print(f"\n  {i}. {email.get('subject', 'No subject')}")
                if 'from' in email and 'emailAddress' in email['from']:
                    print(f"     From: {email['from']['emailAddress']['address']}")
                print(f"     Date: {email.get('receivedDateTime', 'Unknown')}")
                print(f"     Read: {'Yes' if email.get('isRead', False) else 'No'}")
            
            print("\n✅ Success! Your MCP server is working correctly!")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
