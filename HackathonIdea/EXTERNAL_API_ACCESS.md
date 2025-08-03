# Custom Connector Generator API - External Access Guide

## 🌐 API Base URL for External Access

**Replace `YOUR_IP_ADDRESS` with your actual machine's IP address:**

```
http://YOUR_IP_ADDRESS:8000
```

### Finding Your IP Address:

**macOS/Linux:**
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
```

**Windows:**
```cmd
ipconfig
```

**Quick way (macOS):**
```bash
curl -s https://api.ipify.org
```

---

## 📡 API Endpoints for Postman

### 1. Health Check
**GET** `http://YOUR_IP_ADDRESS:8000/health`

**Response:**
```json
{
  "status": "healthy",
  "message": "Custom Connector Generator API is running",
  "agent_status": "initialized",
  "templates_loaded": 7
}
```

---

### 2. Get Available Templates
**GET** `http://YOUR_IP_ADDRESS:8000/templates`

**Response:**
```json
{
  "total_templates": 7,
  "templates": {
    "salesforce": {
      "auth_type": "Oauth2",
      "api_count": 4
    },
    "hubspot": {
      "auth_type": "Oauth2", 
      "api_count": 3
    }
  }
}
```

---

### 3. Generate Connector (Main API)
**POST** `http://YOUR_IP_ADDRESS:8000/generate-connector`

**Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "app_name": "Zoho CRM",
  "auth_type": "OAuth2.0",
  "api_documentation": "https://www.zoho.com/crm/developer/docs/",
  "objects_needed": "Contacts and Deals"
}
```

**Response (Success - 200):**
```json
{
  "success": true,
  "message": "Connector generated successfully",
  "connector_config": {
    "type": "zoho-crm",
    "authDetails": {
      "authType": "Oauth2",
      "prefix": "Bearer",
      "metaParams": {
        "authendpoint": {
          "access_type": "offline",
          "prompt": "consent"
        }
      }
    },
    "name": "Zoho CRM",
    "apiList": [...],
    "integrationPanel": {...}
  },
  "file_path": "/path/to/generated/file.json",
  "generation_time": 12.34
}
```

**Response (Error - 400):**
```json
{
  "success": false,
  "message": "Missing required field: app_name",
  "error": "ValidationError"
}
```

**Response (Error - 500):**
```json
{
  "success": false,
  "message": "Failed to generate connector",
  "error": "Agent processing failed"
}
```

---

### 4. Validate Connector
**POST** `http://YOUR_IP_ADDRESS:8000/validate-connector`

**Headers:**
```
Content-Type: application/json
```

**Request Body:** (Full connector JSON config)
```json
{
  "type": "test-app",
  "authDetails": {...},
  "name": "Test App",
  "apiList": [...],
  "integrationPanel": {...}
}
```

**Response:**
```json
{
  "valid": true,
  "message": "Connector configuration is valid",
  "api_count": 2,
  "card_count": 2,
  "validation_details": {
    "has_auth_details": true,
    "has_api_list": true,
    "has_integration_panel": true,
    "sender_email_api": true
  }
}
```

---

## 🧪 Postman Collection Examples

### Example 1: Basic Connector Generation
```http
POST http://YOUR_IP_ADDRESS:8000/generate-connector
Content-Type: application/json

{
  "app_name": "Monday.com",
  "auth_type": "API Key",
  "api_documentation": "https://developer.monday.com/api-reference",
  "objects_needed": "Boards and Items"
}
```

### Example 2: OAuth2 App
```http
POST http://YOUR_IP_ADDRESS:8000/generate-connector
Content-Type: application/json

{
  "app_name": "Google Workspace",
  "auth_type": "OAuth2.0",
  "api_documentation": "https://developers.google.com/workspace",
  "objects_needed": "Contacts and Calendar Events"
}
```

### Example 3: E-commerce App
```http
POST http://YOUR_IP_ADDRESS:8000/generate-connector
Content-Type: application/json

{
  "app_name": "BigCommerce",
  "auth_type": "API Key",
  "api_documentation": "https://developer.bigcommerce.com/api-reference",
  "objects_needed": "Products and Orders"
}
```

---

## 🛠️ Testing Commands

### Using curl:
```bash
# Health check
curl -X GET http://YOUR_IP_ADDRESS:8000/health

# Generate connector
curl -X POST http://YOUR_IP_ADDRESS:8000/generate-connector \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "Test App",
    "auth_type": "OAuth2.0", 
    "api_documentation": "https://api.testapp.com/docs",
    "objects_needed": "Users and Projects"
  }'
```

### Using Python requests:
```python
import requests

# Your server IP
BASE_URL = "http://YOUR_IP_ADDRESS:8000"

# Test generation
response = requests.post(f"{BASE_URL}/generate-connector", json={
    "app_name": "Slack",
    "auth_type": "OAuth2.0",
    "api_documentation": "https://api.slack.com/",
    "objects_needed": "Channels and Messages"
})

print(response.json())
```

---

## 🚀 Starting the Server for External Access

1. **Start the API server:**
   ```bash
   python start_api.py
   ```

2. **The server will bind to `0.0.0.0:8000`** which allows external connections

3. **Find your IP address:**
   ```bash
   ifconfig | grep "inet " | grep -v 127.0.0.1
   ```

4. **Share this URL with your frontend team:**
   ```
   http://YOUR_ACTUAL_IP:8000
   ```

---

## 🔒 Security Notes

- The API currently has no authentication
- It's running on HTTP (not HTTPS)
- Make sure your firewall allows port 8000
- Consider using a reverse proxy (nginx) for production

---

## 📊 API Response Times

- Health check: ~50ms
- Template listing: ~100ms  
- Connector generation: ~10-30 seconds (depends on AI processing)
- Validation: ~200ms

---

## 🐛 Troubleshooting

**"Connection refused" error:**
- Make sure the API server is running
- Check if port 8000 is open
- Verify the IP address is correct

**"Timeout" error:**
- Connector generation can take 15-30 seconds
- Increase Postman timeout to 60 seconds

**"500 Internal Server Error":**
- Check the server logs
- Ensure AWS credentials are properly configured
- Verify all required dependencies are installed
