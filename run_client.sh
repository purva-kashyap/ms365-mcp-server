#!/bin/bash

# Configuration
# Set these environment variables before running this script
# export MICROSOFT_MCP_CLIENT_ID="your-client-id"
# export MICROSOFT_MCP_CLIENT_SECRET="your-client-secret"
# export MICROSOFT_MCP_TENANT_ID="your-tenant-id"

echo "🔧 Environment Configuration:"
echo "   MICROSOFT_MCP_CLIENT_ID=${MICROSOFT_MCP_CLIENT_ID}"
echo "   MICROSOFT_MCP_CLIENT_SECRET=${MICROSOFT_MCP_CLIENT_SECRET:0:10}..."
echo "   MICROSOFT_MCP_TENANT_ID=${MICROSOFT_MCP_TENANT_ID}"
echo ""

# Run the client
echo "🚀 Running client..."
uv run python client_authcode.py
