#!/usr/bin/env python3
"""Quick test to check which authentication mode is active"""
import os
import sys

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from microsoft_mcp import auth


def main():
    print("🔍 Microsoft MCP Authentication Mode Check\n")
    print("=" * 60)
    
    # Check environment variables
    client_id = os.getenv("MICROSOFT_MCP_CLIENT_ID")
    client_secret = os.getenv("MICROSOFT_MCP_CLIENT_SECRET")
    tenant_id = os.getenv("MICROSOFT_MCP_TENANT_ID", "common")
    
    print(f"Client ID: {client_id or '❌ NOT SET'}")
    print(f"Client Secret: {'✅ SET' if client_secret else '❌ NOT SET'}")
    print(f"Tenant ID: {tenant_id}")
    print("=" * 60)
    
    if not client_id:
        print("\n❌ ERROR: MICROSOFT_MCP_CLIENT_ID is not set!")
        print("\nPlease set it:")
        print('export MICROSOFT_MCP_CLIENT_ID="your-client-id"')
        return 1
    
    # Test the app initialization
    try:
        app = auth.get_app()
        app_type = type(app).__name__
        
        print(f"\n✅ MSAL App initialized: {app_type}")
        
        if client_secret:
            print("\n🔐 Mode: CONFIDENTIAL CLIENT")
            print("   • Using client secret for authentication")
            print("   • No PKCE required")
            print("   • Best for production server-side apps")
        else:
            print("\n🔓 Mode: PUBLIC CLIENT")
            print("   • Using PKCE for authentication")
            print("   • No client secret required")
            print("   • Best for development and desktop apps")
        
        print(f"\n📍 Redirect URI: {auth.REDIRECT_URI}")
        print(f"📁 Token Cache: {auth.CACHE_FILE}")
        
        # Check if token cache exists
        if os.path.exists(auth.CACHE_FILE):
            print(f"   ✅ Token cache found")
            
            # Check if there are accounts
            accounts = auth.list_accounts()
            if accounts:
                print(f"\n👥 Authenticated Accounts: {len(accounts)}")
                for acc in accounts:
                    print(f"   • {acc.username}")
            else:
                print("\n👥 No authenticated accounts yet")
        else:
            print(f"   ℹ️  Token cache not found (will be created on first auth)")
            print("\n👥 No authenticated accounts yet")
        
        print("\n" + "=" * 60)
        print("✅ Setup looks good! Ready to authenticate.")
        print("\nNext steps:")
        print("1. Run the server: python -m microsoft_mcp.server")
        print("2. Run the client: python client_authcode.py")
        print("=" * 60)
        
        return 0
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
