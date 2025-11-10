"""Decode and inspect the access token to see what scopes it has"""
import asyncio
import json
import base64
from fastmcp import Client


def decode_jwt_payload(token):
    """Decode JWT token payload (without verification - just for inspection)"""
    try:
        # JWT format: header.payload.signature
        parts = token.split('.')
        if len(parts) != 3:
            return None
        
        # Decode payload (add padding if needed)
        payload = parts[1]
        padding = 4 - len(payload) % 4
        if padding != 4:
            payload += '=' * padding
        
        decoded = base64.urlsafe_b64decode(payload)
        return json.loads(decoded)
    except Exception as e:
        print(f"Error decoding token: {e}")
        return None


async def main():
    print("🔍 Inspecting Access Token...")
    print("=" * 70)
    
    try:
        async with Client("http://0.0.0.0:8001/mcp/") as client:
            # Check accounts
            accounts_result = await client.call_tool("list_accounts", {})
            
            if not accounts_result.content or len(accounts_result.content) == 0:
                print("❌ No authenticated accounts found")
                return
            
            accounts = json.loads(accounts_result.content[0].text)
            
            if not accounts:
                print("❌ No authenticated accounts")
                return
            
            account = accounts[0] if isinstance(accounts, list) else accounts
            account_id = account.get('account_id') if isinstance(account, dict) else None
            username = account.get('username') if isinstance(account, dict) else None
            
            print(f"✅ Account: {username}")
            print(f"   ID: {account_id}")
            
            # Read the token cache file directly
            import os
            cache_file = os.path.expanduser("~/.microsoft_mcp_token_cache.json")
            
            if not os.path.exists(cache_file):
                print(f"\n❌ Token cache not found at {cache_file}")
                return
            
            print(f"\n📄 Reading token cache: {cache_file}")
            
            with open(cache_file, 'r') as f:
                cache_data = json.load(f)
            
            # Find access tokens in cache
            if 'AccessToken' in cache_data:
                tokens = cache_data['AccessToken']
                print(f"\n✅ Found {len(tokens)} access token(s) in cache")
                
                for token_key, token_data in tokens.items():
                    print(f"\n🔑 Token: {token_key[:50]}...")
                    
                    if 'secret' in token_data:
                        access_token = token_data['secret']
                        print(f"   Length: {len(access_token)} characters")
                        
                        # Decode token
                        payload = decode_jwt_payload(access_token)
                        
                        if payload:
                            print(f"\n📋 Token Payload:")
                            print(f"   Audience (aud): {payload.get('aud', 'N/A')}")
                            print(f"   Issuer (iss): {payload.get('iss', 'N/A')}")
                            print(f"   App ID (appid): {payload.get('appid', 'N/A')}")
                            
                            # Most important: scopes
                            scp = payload.get('scp', '')
                            if scp:
                                scopes = scp.split(' ')
                                print(f"\n   ✨ GRANTED SCOPES:")
                                for scope in scopes:
                                    print(f"      • {scope}")
                                    
                                # Check for required scopes
                                if 'Mail.Read' in scopes:
                                    print(f"\n   ✅ Mail.Read is granted!")
                                else:
                                    print(f"\n   ❌ Mail.Read is NOT in the token!")
                                    print(f"\n   This is why you're getting 401 errors.")
                                    print(f"\n   📋 To fix:")
                                    print(f"   1. Go to Azure Portal → App Registrations")
                                    print(f"   2. Find your app (Client ID in token)")
                                    print(f"   3. API permissions → Add Mail.Read")
                                    print(f"   4. Grant admin consent")
                                    print(f"   5. Delete cache: rm {cache_file}")
                                    print(f"   6. Re-authenticate")
                                
                                if 'User.Read' in scopes:
                                    print(f"   ✅ User.Read is granted")
                            else:
                                print(f"   ⚠️  No 'scp' claim found in token")
                                # Check for roles instead
                                roles = payload.get('roles', [])
                                if roles:
                                    print(f"   Roles: {roles}")
                        else:
                            print(f"   ❌ Could not decode token payload")
                    
                    print(f"   Expires: {token_data.get('expires_on', 'Unknown')}")
            else:
                print("\n❌ No AccessToken found in cache")
                print(f"\nCache keys: {list(cache_data.keys())}")
            
            print("\n" + "=" * 70)
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
