#!/bin/bash

# Set environment variables
# Set these before running this script or uncomment and fill in:
# export MICROSOFT_MCP_CLIENT_ID="your-client-id"
# export MICROSOFT_MCP_CLIENT_SECRET="your-client-secret"
# export MICROSOFT_MCP_TENANT_ID="your-tenant-id"

echo "🚀 Starting Microsoft MCP Server..."
echo "   Client ID: $MICROSOFT_MCP_CLIENT_ID"
echo "   Tenant ID: $MICROSOFT_MCP_TENANT_ID"
echo "   Client Secret: ${MICROSOFT_MCP_CLIENT_SECRET:0:10}..."
echo ""

# Run the server
uv run microsoft-mcp
