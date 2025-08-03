#!/bin/bash
# 
# Curl Examples for Custom Connector Generator API
# 
# These examples show how to test the API using curl commands.
# Make sure the API server is running first: python start_api.py
#

API_URL="http://localhost:8000"

echo "🧪 Custom Connector Generator API - Curl Test Examples"
echo "========================================================"

# Test 1: Health Check
echo ""
echo "🏥 1. Health Check"
echo "Command: curl -X GET $API_URL/health"
curl -X GET "$API_URL/health" | jq '.'

# Test 2: Get Templates
echo ""
echo ""
echo "📚 2. Get Available Templates"
echo "Command: curl -X GET $API_URL/templates"
curl -X GET "$API_URL/templates" | jq '.'

# Test 3: Generate Connector - Zoho CRM Example
echo ""
echo ""
echo "🚀 3. Generate Connector - Zoho CRM"
echo "Command: curl -X POST $API_URL/generate-connector ..."
curl -X POST "$API_URL/generate-connector" \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "Zoho CRM",
    "auth_type": "OAuth2",
    "api_documentation": "https://www.zoho.com/crm/developer/docs/api/v2/",
    "objects_needed": "Contacts and Deals"
  }' | jq '.'

# Test 4: Generate Connector - API Key Example
echo ""
echo ""
echo "🔑 4. Generate Connector - API Key Auth"
echo "Command: curl -X POST $API_URL/generate-connector ..."
curl -X POST "$API_URL/generate-connector" \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "Custom Analytics",
    "auth_type": "API Key",
    "api_documentation": "Custom analytics API with user tracking and reporting endpoints",
    "objects_needed": "Users and Analytics Reports"
  }' | jq '.'

# Test 5: Generate and Save Connector
echo ""
echo ""
echo "💾 5. Generate and Save Connector"
echo "Command: curl -X POST $API_URL/generate-and-save ..."
curl -X POST "$API_URL/generate-and-save" \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "Stripe",
    "auth_type": "Bearer Token",
    "api_documentation": "https://stripe.com/docs/api",
    "objects_needed": "Customers and Payment Methods"
  }' | jq '.'

echo ""
echo ""
echo "✅ All curl tests completed!"
echo ""
echo "📝 Additional Test Examples:"
echo ""
echo "# Test with different app types:"
echo "curl -X POST $API_URL/generate-connector -H 'Content-Type: application/json' -d '{\"app_name\":\"HubSpot\",\"auth_type\":\"OAuth2\",\"api_documentation\":\"https://developers.hubspot.com/docs/api/overview\",\"objects_needed\":\"Contacts and Companies\"}'"
echo ""
echo "curl -X POST $API_URL/generate-connector -H 'Content-Type: application/json' -d '{\"app_name\":\"Shopify\",\"auth_type\":\"API Key\",\"api_documentation\":\"https://shopify.dev/api\",\"objects_needed\":\"Products and Orders\"}'"
echo ""
echo "# Save response to file:"
echo "curl -X POST $API_URL/generate-connector -H 'Content-Type: application/json' -d '{...}' > generated_connector.json"
