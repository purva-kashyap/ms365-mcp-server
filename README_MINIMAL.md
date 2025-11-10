# Microsoft MCP Server - Minimal Setup

A minimal Microsoft MCP server with only email reading and user profile functionality.

## Features

- ✅ OAuth 2.0 Authorization Code Flow authentication
- ✅ User profile retrieval
- ✅ Email reading (list, get, search)
- ✅ Token caching for persistent sessions
- ✅ Streamable HTTP transport (MCP over HTTP)

## Available Tools

### Authentication
- `list_accounts` - List authenticated accounts
- `authenticate_account` - Start OAuth flow
- `complete_authentication` - Finish OAuth with code

### User Profile
- `get_user_profile` - Get user profile (name, email, job title, etc.)

### Email
- `list_emails` - List emails from a folder (inbox, sent, etc.)
- `get_email` - Get detailed email by ID
- `search_emails` - Search emails by query

## Setup

### 1. Azure AD App Registration

1. Go to [Azure Portal](https://portal.azure.com) → Azure Active Directory → App registrations
2. Click "New registration"
3. Set redirect URI: `http://localhost:8888/callback` (Web platform)
4. Under "API permissions", add Microsoft Graph delegated permissions:
   - `User.Read`
   - `Mail.Read`
   - `Mail.ReadWrite`
5. Copy the Application (client) ID

### 2. Environment Variables

Create a `.env` file:

```bash
MICROSOFT_MCP_CLIENT_ID=your-client-id-here
MICROSOFT_MCP_REDIRECT_URI=http://localhost:8888/callback
```

### 3. Install Dependencies

```bash
uv pip install fastmcp msal httpx python-dotenv
```

## Usage

### Start the Server

```bash
cd /Users/purvakashyap/Projects/streamable-http-mcp/microsoft-mcp
MICROSOFT_MCP_CLIENT_ID=your-client-id PORT=8001 uv run python -m microsoft_mcp.server
```

### Run the Client

```bash
python simple_client.py
```

The simple client will:
1. Check for existing authenticated accounts
2. Get user profile
3. List recent emails

### First-Time Authentication

Use the `client_authcode.py` for full authentication flow:

```bash
python client_authcode.py
```

This will:
1. Open your browser for Microsoft login
2. Redirect to callback URL
3. You paste the callback URL back
4. Completes authentication and caches tokens

## Token Cache

Tokens are cached at: `~/.microsoft_mcp_token_cache.json`

To start fresh:
```bash
rm ~/.microsoft_mcp_token_cache.json
```

## Project Structure

```
microsoft-mcp/
├── src/microsoft_mcp/
│   ├── server.py          # FastMCP server
│   ├── auth.py            # OAuth 2.0 auth logic
│   ├── graph.py           # Microsoft Graph API calls
│   └── tools.py           # MCP tool definitions (minimal)
├── simple_client.py       # Simple client for testing
├── client_authcode.py     # Full auth flow client
└── .env                   # Environment variables
```

## Removed Features

The following have been removed to keep it minimal:
- Calendar operations
- File/OneDrive operations  
- Contact management
- Email sending/drafting
- Task management
- Device code flow (kept auth code flow only)

## Scopes Used

The server requests: `https://graph.microsoft.com/.default`

This includes all permissions granted to the app in Azure AD.

## Troubleshooting

### "No accounts found"
- Run `client_authcode.py` to authenticate first
- Check token cache exists: `ls -la ~/.microsoft_mcp_token_cache.json`

### "Failed to acquire token"
- Token may have expired
- Delete cache and re-authenticate
- Check Azure AD app permissions

### Connection errors
- Ensure server is running on port 8001
- Check firewall settings
- Verify MICROSOFT_MCP_CLIENT_ID is set

## API Examples

### Get User Profile
```python
profile = await client.call_tool("get_user_profile", {
    "account_id": account_id
})
```

### List Emails
```python
emails = await client.call_tool("list_emails", {
    "account_id": account_id,
    "folder": "inbox",
    "limit": 10,
    "include_body": True
})
```

### Search Emails
```python
results = await client.call_tool("search_emails", {
    "account_id": account_id,
    "query": "meeting notes",
    "limit": 20
})
```
