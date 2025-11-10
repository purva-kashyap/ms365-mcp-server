#!/bin/bash

# Microsoft MCP Server Startup Script
# Sets all required environment variables and starts the server

echo "🔧 Setting up environment..."

# Required environment variables
# Set these before running this script or uncomment and fill in:
# export MICROSOFT_MCP_CLIENT_ID="your-client-id"
# export MICROSOFT_MCP_CLIENT_SECRET="your-client-secret"
# export MICROSOFT_MCP_TENANT_ID="your-tenant-id"

echo "✅ Environment variables set:"
echo "   MICROSOFT_MCP_CLIENT_ID=${MICROSOFT_MCP_CLIENT_ID}"
echo "   MICROSOFT_MCP_CLIENT_SECRET=${MICROSOFT_MCP_CLIENT_SECRET:0:10}..."
echo "   MICROSOFT_MCP_TENANT_ID=${MICROSOFT_MCP_TENANT_ID}"
echo ""

# Kill any existing process on port 8000
echo "🧹 Cleaning up port 8000..."
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
sleep 1

# Start the server
echo "🚀 Starting server..."
echo ""
uv run microsoft-mcp
