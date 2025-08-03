# Custom Connector Integration Agent

An AI-powered agent built with AWS Strands that generates custom connector configurations by learning from existing JSON templates. The agent understands connector patterns and creates new integrations based on user requirements.

## 🎯 Overview

This agent solves the problem of manually creating connector configurations for various applications and services. Instead of writing JSON configurations from scratch, users provide four simple inputs and get a complete, properly-formatted connector configuration.

## 🧠 How It Works

### 1. **Learning Phase**
The agent analyzes existing connector templates in the `templates/` folder to understand:
- Authentication patterns (OAuth2, API Key, Basic Auth)
- API endpoint structures 
- Request/response formats
- Naming conventions and best practices

### 2. **Generation Phase**
Based on four user inputs, the agent generates a complete connector configuration:

**Required Inputs:**
- **App Name**: The name of the application (e.g., "Salesforce", "Custom CRM")
- **App Auth Type**: Authentication method (e.g., "OAuth2.0", "API Key") 
- **App's API Documentation**: URL or description of the API documentation
- **Objects Needed**: Data/objects the user wants to access (e.g., "Contacts and Leads")

**Output:**
- Complete JSON connector configuration following established patterns
- Proper authentication setup
- API endpoints for requested objects
- Validation and error handling
- Professional naming and descriptions

## 📁 Project Structure

```
HackathonIdea/
├── agents/
│   ├── connector_generator_agent.py  # Main agent implementation
│   ├── naming_agent.py              # Existing naming agent
│   ├── weather_agent.py             # Existing weather agent
│   └── file_operations_agent.py     # Existing file operations agent
├── templates/                       # JSON connector templates
│   ├── salesforce.json             # Salesforce connector template
│   ├── hubspot.json                # HubSpot connector template
│   ├── shopify.json                # Shopify connector template
│   ├── woocommerce.json            # WooCommerce connector template
│   ├── pipedrive.json              # Pipedrive connector template
│   ├── netsuite.json               # NetSuite connector template
│   └── copper.json                 # Copper connector template
├── test_connector_generator.py      # Test script
└── README.md                        # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- AWS Bedrock access configured
- Strands Agents installed

### Installation

1. **Install dependencies** (if not already done):
```bash
pip install strands-agents strands-agents-tools python-dotenv boto3
```

2. **Configure environment** (already done in your `.env`):
```bash
# Your .env file should have:
AWS_REGION=us-west-2
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_SESSION_TOKEN=your_session_token
DEFAULT_MODEL_PROVIDER=bedrock
DEFAULT_MODEL_NAME=anthropic.claude-3-5-sonnet-20241022-v2:0
```

### Running the Agent

#### Option 1: Interactive Mode (Recommended)
```bash
cd /Users/pranav/Desktop/HackathonIdea
python3 agents/connector_generator_agent.py
```

This will start an interactive session where you'll be prompted for:
- App Name
- Authentication Type
- API Documentation
- Required Objects

#### Option 2: Programmatic Usage
```python
from agents.connector_generator_agent import ConnectorGeneratorAgent

# Initialize the agent
generator = ConnectorGeneratorAgent()

# Generate a connector
result = generator.generate_connector(
    app_name="Salesforce",
    auth_type="OAuth2.0", 
    api_documentation="https://developer.salesforce.com/docs/atlas.en-us.api_rest.meta/api_rest/",
    objects_needed="Contact and Lead information"
)

print(result)
```

#### Option 3: Test the Setup
```bash
python3 test_connector_generator.py
```

## 📋 Examples

### Example 1: Salesforce Integration
**Input:**
- App Name: `Salesforce`
- Auth Type: `OAuth2.0`
- API Docs: `https://developer.salesforce.com/docs/atlas.en-us.api_rest.meta/api_rest/`
- Objects: `Contact and Lead information`

**Output:** Complete JSON configuration with OAuth2 setup and Contact/Lead endpoints

### Example 2: Custom CRM
**Input:**
- App Name: `MyCustomCRM` 
- Auth Type: `API Key`
- API Docs: `REST API with /contacts and /companies endpoints, requires X-API-Key header`
- Objects: `Contacts and Companies`

**Output:** Complete JSON configuration with API Key authentication and specified endpoints

## 🎓 Template Learning

The agent learns from existing templates to understand:

### Authentication Patterns
- **OAuth2**: Authorization flows, token endpoints, refresh tokens, scopes
- **API Key**: Header-based authentication, key names, prefixes
- **Basic Auth**: Username/password combinations
- **Bearer Token**: Token-based authentication

### API Endpoint Patterns
- **CRUD Operations**: Create, Read, Update, Delete endpoints
- **Query Parameters**: Filtering, pagination, field selection
- **Request Bodies**: JSON structures for POST/PUT operations
- **Response Structures**: Expected data formats and error handling

### Naming Conventions
- **Field Names**: Consistent camelCase for properties
- **Key Names**: snake_case for internal identifiers
- **URLs**: Proper variable substitution patterns
- **Descriptions**: Professional, clear descriptions

## 🔧 Customization

### Adding New Templates
1. Add new JSON template files to the `templates/` folder
2. Follow the established structure and naming conventions
3. Restart the agent to learn from new templates

### Modifying the Agent
The agent's behavior can be customized by modifying:
- `CONNECTOR_GENERATION_SYSTEM_PROMPT`: Core instructions and expertise
- `_learn_templates()`: Template learning logic
- `generate_connector()`: Generation process
- `get_template_analysis()`: Context provided to the AI model

## 🧪 Testing

Run the test suite to verify everything is working:

```bash
python3 test_connector_generator.py
```

The test suite validates:
- Template loading from the `templates/` folder
- Agent initialization with Strands
- Connector generation with sample inputs
- JSON validation of generated configurations

## 📊 Supported Connectors

Currently learned from these connector types:
- **CRM Systems**: Salesforce, HubSpot, Pipedrive, Copper
- **E-commerce**: Shopify, WooCommerce  
- **ERP Systems**: NetSuite
- **Custom Applications**: Any REST API with proper documentation

## 🛠️ Troubleshooting

### Common Issues

**1. Agent initialization fails**
- Check AWS credentials in `.env` file
- Verify Bedrock access and model availability
- Ensure Strands Agents is properly installed

**2. Template learning fails**  
- Verify JSON templates are valid
- Check file permissions in `templates/` folder
- Ensure template files follow expected structure

**3. Generated JSON is invalid**
- The agent validates JSON before saving
- Check API documentation format in input
- Try with simpler object requirements first

**4. Authentication setup incorrect**
- Verify auth type matches API documentation
- Check that required OAuth2 parameters are included
- Ensure API key formats match the target service

### Debug Mode

Enable debug mode by setting in your `.env`:
```bash
STRANDS_DEBUG=true
LOG_LEVEL=DEBUG
```

## 🤝 Contributing

To contribute to this project:

1. **Add new templates**: Create JSON files in `templates/` folder
2. **Improve prompts**: Enhance the system prompt for better generation
3. **Add validation**: Implement additional JSON validation rules
4. **Extend functionality**: Add support for new authentication types

## 📖 API Reference

### ConnectorGeneratorAgent Class

#### Methods

**`__init__()`**
Initialize the agent and learn from templates.

**`generate_connector(app_name, auth_type, api_documentation, objects_needed)`**
Generate a connector configuration.
- Returns: Generated JSON configuration as string
- Raises: Exception if generation fails

**`save_generated_connector(connector_config, app_name)`**  
Save generated configuration to file.
- Returns: Path to saved file
- Raises: Exception if JSON is invalid or save fails

**`interactive_generation()`**
Run interactive mode for user input.

**`get_template_analysis()`**
Get analysis of learned templates for context.
- Returns: Formatted string with template patterns

## 🎉 Next Steps

Now that your Custom Connector Generator Agent is ready:

1. **Test it** with the interactive mode
2. **Add your specific connector templates** to the `templates/` folder
3. **Customize the system prompt** for your specific use cases
4. **Generate connectors** for your applications!

The agent is designed to learn and improve from the templates you provide, making it more accurate and useful for your specific integration needs.
