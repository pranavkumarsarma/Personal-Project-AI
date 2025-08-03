# 🚀 Connector Generator API - Deployment Guide

## Quick Setup for New Systems

### Prerequisites
1. **Python 3.12+** installed
2. **AWS CLI** configured with valid credentials
3. **Git** (optional, for cloning)

### Step 1: Clone/Copy Project
```bash
# Option A: If using git
git clone <your-repo-url>
cd HackathonIdea

# Option B: Copy the entire HackathonIdea folder to their system
```

### Step 2: Install Dependencies
```bash
# Install Python packages
pip install -r requirements.txt

# Install additional packages if needed
pip install python-dotenv
```

### Step 3: Configure Environment
Create a `.env` file in the root directory:
```bash
# AWS Configuration (if not using AWS CLI)
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=us-east-1

# Optional: Set custom model
AWS_BEDROCK_MODEL=anthropic.claude-3-5-haiku-20241022-v1:0
```

### Step 4: Verify AWS Strands Setup
```bash
# Test AWS credentials
aws sts get-caller-identity

# Install AWS Strands (if not already installed)
pip install strands-agents-tools strands
```

### Step 5: Start the API Server
```bash
# Start the server
python3 start_api.py
```

The API will be available at:
- Local: `http://localhost:8000`
- Network: `http://0.0.0.0:8000`

### Step 6: Test the API
```bash
# Health check
curl http://localhost:8000/health

# Test connector generation
curl -X POST http://localhost:8000/generate-connector \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "Test CRM",
    "auth_type": "API Key", 
    "api_documentation": "Test API with standard REST endpoints",
    "objects_needed": "contacts"
  }'
```

## 🌐 Alternative Public Access Options

### Option A: Use ngrok (Requires Account)
```bash
# Install ngrok
brew install ngrok  # macOS
# or download from https://ngrok.com

# Create account at https://ngrok.com and get auth token
ngrok authtoken YOUR_AUTH_TOKEN

# Start tunnel
ngrok http 8000
```

### Option B: Use bore (Free - Currently Running)
```bash
# Install bore
brew install bore-cli

# Start tunnel  
bore local 8000 --to bore.pub
```

### Option C: Deploy to Cloud
- **Heroku**: Easy deployment platform
- **Railway**: Simple Python app hosting
- **DigitalOcean App Platform**: Managed hosting
- **AWS EC2**: Full control deployment

## 🔧 Troubleshooting

### Common Issues:
1. **AWS Credentials**: Ensure AWS CLI is configured or .env file exists
2. **Port Conflicts**: Change port in start_api.py if 8000 is occupied
3. **Python Version**: Requires Python 3.12+ for compatibility
4. **Missing Templates**: Ensure templates/ folder exists with JSON files

### Debug Commands:
```bash
# Check Python version
python3 --version

# Verify AWS setup
aws configure list

# Test agent directly
python3 agents/connector_generator_agent.py
```

## 📋 File Structure Required:
```
HackathonIdea/
├── agents/
│   └── connector_generator_agent.py
├── api/
│   ├── connector_api.py
│   └── main.py
├── templates/
│   ├── salesforce.json
│   ├── hubspot.json
│   └── ... (other template files)
├── requirements.txt
├── start_api.py
└── .env (create this)
```

## 🚀 Quick Start Command:
```bash
# One-liner setup (after copying files)
pip install -r requirements.txt && python3 start_api.py
```
