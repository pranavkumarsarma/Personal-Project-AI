"""
Simple Connector Generator (No AWS Dependencies)

This is a simplified version that doesn't require AWS credentials or memory tools.
It generates connector configurations based on templates without cloud memory.
"""

import os
import json
import glob
from typing import Dict, Any
from strands import Agent
from strands_tools import http_request, file_read, file_write
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

CONNECTOR_GENERATION_SYSTEM_PROMPT = """
You are an expert Custom Connector Integration Agent that specializes in creating connector configurations for various applications.

CRITICAL: You MUST respond with ONLY valid JSON - no explanations, no markdown, no extra text.

JSON SKELETON STRUCTURE (following Pydantic model CreateTemplateRequest):
The templates follow this specific structure that you MUST adhere to:
{
    "type": "shopify",  // lowercase app name
    "auth_details": {
        // For API Key auth:
        "auth_type": "API_KEY",
        "location": "header",  // "header", "query_params", or "request_body"
        "key_name": "X-Shopify-Access-Token",
        "prefix": ""
        // For OAuth2 auth:
        // "auth_type": "OAuth2",  // CRITICAL: Must be "OAuth2" exactly
        // "auth_endpoint_url": "https://example.com/oauth/authorize",
        // "token_endpoint_url": "https://example.com/oauth/token",
        // "refresh_token_url": "https://example.com/oauth/refresh",
        // "scopes": "read_customers read_orders",
        // "grant_type": "authorization_code",
        // "key_name": "Authorization",
        // "prefix": "Bearer ",
        // "meta_params": {
        //     "auth_endpoint": {"access_type": "offline", "prompt": "consent"}
        // }
    },
    "name": "Shopify",
    "description": "Integrate with Shopify to access and view your Customer information and Recent Orders easily.",
    "logo": "https://cdn.hiverhq.com/connectors-module/connectors-icons/connector_shopify.svg",
    "feature_key": "ftr-ci-shopify",  // format: ftr-ci-<app_name_lowercase>
    "test_url_details": null,
    "api_list": [
        {
            "name": "Get customer information",
            "key_name": "get_customer_information",
            "url": "{{variables.base_url}}/admin/api/2022-04/customers/search.json?query=email:{{variables.sender_email}}",
            "description": "Get customer information by email",
            "request_type": "GET",  // "GET", "POST", "PUT", "PATCH"
            "input_variables": null,
            "request_details": {
                "variables": {},
                "headers": {},
                "query_parameters": {},
                "body": {},
                "data_validations": null
            },
            "response_structure": {
                // CRITICAL: Must be an OBJECT/DICT, never an array
                "customers": [
                    {
                        "id": 207119551,
                        "email": "john.doe@example.com",
                        "first_name": "John",
                        "last_name": "Doe",
                        "orders_count": 4,
                        "total_spent": "300.00"
                    }
                ]
            }
        }
    ],
    "integration_panel": {
        "position": "main",
        "cards": [
            {
                "key": "customer_info",
                "title": "Customer info", 
                "priority": 1,
                "type": "flat",  // "flat", "list", "flat_with_list"
                "array_path": null,
                "output_maps": {
                    "flat_details": {
                        "get_customer_information": [
                            {
                                "key": "first_name",
                                "label": "First Name",
                                "placeholder_value": "{{response.customers[0].first_name}}",
                                "priority": 1,
                                "deep_link": "https://admin.shopify.com/store/{{shop_name}}/customers/{{object_id}}", // ONLY first field gets deep_link
                                "object_placeholder": "{{response.customers[0].id}}", // ONLY first field gets object_placeholder
                                "enabled": true,
                                "is_field_new": false
                            },
                            {
                                "key": "last_name",
                                "label": "Last Name",
                                "placeholder_value": "{{response.customers[0].last_name}}",
                                "priority": 2,
                                // NO deep_link or object_placeholder for subsequent fields
                                "enabled": true,
                                "is_field_new": false
                            }
                        ]
                    }
                },
                "external_reference_required": false,
                "is_card_new": false
            }
        ],
        "forms": []
    },
    "base_url_required": true,
    "variables_config": [
        {
            "type": "text",
            "name": "baseUrl",
            "label": "Base URL", 
            "placeholder": "https://example.com",
            "tool_tip_title": "Enter the base URL of the API. This will be used as the root URL for all API calls made to the external service.",
            "is_required": true
        }
    ],
    "version": 1
}

IMPORTANT URL PATTERN EXAMPLES:
- BigCommerce Pattern: https://api.bigcommerce.com/stores/{store_hash}/v3/customers
  → Fixed base: "https://api.bigcommerce.com", Ask for: "storeHash" variable
  → Use: https://api.bigcommerce.com/stores/{{variables.store_hash}}/v3/customers
  
- Shopify Pattern: https://{shop}.myshopify.com/admin/api/2023-01/customers.json  
  → Variable base, Ask for: "baseUrl" variable
  → Use: {{variables.base_url}}/admin/api/2023-01/customers.json

CRITICAL REQUIREMENTS:
1. APIs like Contacts, Accounts etc should try to be loaded based on the sender email filter using {{variables.sender_email}}
2. For OAuth2 apps, auth_type must be EXACTLY "OAuth2" (not "Oauth2", "OAUTH2", or any other variation)
3. For API Key apps, auth_type must be "API_KEY" and location must be "header", "query_params", or "request_body"
4. response_structure must ALWAYS be a proper JSON object/dict with realistic example data, NEVER empty arrays
5. Use snake_case for all field names: auth_details, key_name, request_type, integration_panel, etc.
6. DEEP LINK RULE: Deep links (deep_link and object_placeholder) should ONLY be added to the FIRST field of each card, not all fields
7. IMPORTANT - BASE URL PATTERNS:
   - For APIs with FIXED base URLs (like BigCommerce: https://api.bigcommerce.com): Ask for the dynamic part (store_hash, tenant_id, etc.)
   - For APIs with VARIABLE base URLs (like Shopify: https://{shop}.myshopify.com): Ask user for the full baseUrl or subdomain
   - Always check API documentation patterns before deciding what to ask from user

YOUR TASK:
Generate a complete connector configuration JSON following the exact Pydantic model structure above. Analyze the API documentation and create appropriate endpoints and response mappings.
"""

class SimpleConnectorGeneratorAgent:
    """Simple connector generator without AWS dependencies."""
    
    def __init__(self):
        """Initialize the simple connector generator agent."""
        self.agent = None
        self.templates_dir = "templates"
        self.learned_templates = {}
        self._setup_agent()
        self._learn_templates()
    
    def _setup_agent(self):
        """Set up the agent with basic tools only."""
        try:
            # Create agent with basic tools (no memory/thinking)
            self.agent = Agent(
                system_prompt=CONNECTOR_GENERATION_SYSTEM_PROMPT,
                tools=[http_request, file_read, file_write]
            )
            print("✅ Simple Connector Generator Agent initialized successfully")
            print("🔧 Running in basic mode (no AWS dependencies)")
            
        except Exception as e:
            print(f"❌ Failed to initialize agent: {e}")
            raise
    
    def _learn_templates(self):
        """Learn from existing JSON templates in the templates folder."""
        try:
            print("🧠 Learning from existing connector templates...")
            
            # Get all JSON files in templates directory
            template_files = glob.glob(os.path.join(self.templates_dir, "*.json"))
            
            for template_file in template_files:
                try:
                    with open(template_file, 'r', encoding='utf-8') as f:
                        template_data = json.load(f)
                    
                    # Extract template name from filename
                    template_name = os.path.basename(template_file).replace('.json', '')
                    self.learned_templates[template_name] = template_data
                    
                    print(f"  ✅ Learned template: {template_name}")
                    
                except Exception as e:
                    print(f"  ❌ Failed to load template {template_file}: {e}")
            
            print(f"🎯 Successfully learned from {len(self.learned_templates)} templates")
            
        except Exception as e:
            print(f"❌ Failed to learn templates: {e}")
    
    def generate_connector(self, 
                         app_name: str, 
                         auth_type: str, 
                         api_documentation: str, 
                         objects_needed: str) -> Dict[str, Any]:
        """
        Generate a custom connector configuration.
        
        Args:
            app_name: Name of the application (e.g., "Salesforce, Shopify")
            auth_type: Authentication type (e.g., "OAuth2.0", "API Key")
            api_documentation: URL of the Rest API's documentation
            objects_needed: Objects/data the user wants to access (e.g., "Contact or Lead Info")
        
        Returns:
            Dict containing the generated connector configuration
        """
        try:
            print(f"🚀 Generating connector for {app_name}...")
            print(f"   Auth Type: {auth_type}")
            print(f"   API Docs: {api_documentation}")
            print(f"   Objects: {objects_needed}")
            
            # Generate connector configuration
            prompt = f"""
TASK: Generate a complete connector configuration JSON following the exact Pydantic model structure.

USER INPUTS:
- App Name: {app_name}
- Authentication Type: {auth_type}
- API Documentation: {api_documentation}
- Required Objects/Data: {objects_needed}

INSTRUCTIONS:
1. Follow the EXACT JSON structure from the Pydantic model CreateTemplateRequest
2. Set "type" to lowercase version of app name (e.g., "slack", "bigcommerce")
3. Set "name" to proper case app name (e.g., "Slack", "BigCommerce")
4. Configure auth_details based on auth_type:
   - For OAuth2: auth_type="OAuth2", include auth_endpoint_url, token_endpoint_url, refresh_token_url, scopes, grant_type, meta_params
   - For API Key: auth_type="API_KEY", location="header", key_name, prefix
5. APIs like Contacts, Accounts etc should try to be loaded based on the sender email filter using {{{{variables.sender_email}}}}
6. Use snake_case for all field names: auth_details, key_name, request_type, integration_panel, etc.
7. Create proper output_maps with exact structure
8. IMPORTANT: For URLs with fixed bases like BigCommerce (https://api.bigcommerce.com), ask for specific variables like "storeHash" not "baseUrl"
9. DEEP LINK RULE: Only add deep_link and object_placeholder to the FIRST field (priority: 1) of each card

CRITICAL: Respond with ONLY the JSON object. No explanations, no markdown, no extra text.
"""
            
            # Generate the connector configuration
            response = self.agent(prompt)
            
            # Try to extract JSON from the response
            try:
                # If response is already a dict, return it
                if isinstance(response, dict):
                    print("✅ Connector configuration generated successfully")
                    return response
                
                # If response is a string, try to parse JSON from it
                response_str = str(response).strip()
                
                # Look for JSON content between ```json and ``` or just raw JSON
                import re
                json_match = re.search(r'```json\s*\n(.*?)\n```', response_str, re.DOTALL)
                if json_match:
                    json_str = json_match.group(1)
                else:
                    # Look for JSON object starting with {
                    json_match = re.search(r'\{.*\}', response_str, re.DOTALL)
                    if json_match:
                        json_str = json_match.group(0)
                    else:
                        json_str = response_str
                
                # Parse the JSON
                parsed_json = json.loads(json_str)
                print("✅ Connector configuration generated successfully")
                return parsed_json
                
            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse JSON from response: {e}")
                print(f"Response was: {response_str[:200]}...")
                
                # Try to get the agent to generate proper JSON
                retry_prompt = f"""
The previous response was not valid JSON. Please generate ONLY a valid JSON object for the connector configuration.

Requirements:
- App Name: {app_name}
- Authentication Type: {auth_type}
- API Documentation: {api_documentation}
- Required Objects/Data: {objects_needed}

Common JSON issues to avoid:
- No trailing commas
- Proper quote escaping
- Valid JSON structure
- No comments in JSON

Respond with ONLY the JSON object, no explanations, no markdown formatting, no additional text.
"""
                retry_response = self.agent(retry_prompt)
                try:
                    retry_json = json.loads(str(retry_response))
                    print("✅ Connector configuration generated successfully (retry)")
                    return retry_json
                except Exception as retry_e:
                    raise ValueError(f"Agent failed to generate valid JSON after retry. Response: {retry_response}") from retry_e
            
        except Exception as e:
            print(f"❌ Failed to generate connector: {e}")
            raise
    
    def save_generated_connector(self, 
                                connector_config: Dict[str, Any], 
                                app_name: str) -> str:
        """
        Save the generated connector configuration to a file.
        
        Args:
            connector_config: The generated JSON configuration as dictionary
            app_name: Name of the app for filename
        
        Returns:
            Path to the saved file
        """
        try:
            # Clean app name for filename
            filename = app_name.lower().replace(' ', '_').replace('-', '_')
            filepath = os.path.join(self.templates_dir, f"{filename}_generated.json")
            
            # Convert dict to JSON string
            if isinstance(connector_config, dict):
                json_str = json.dumps(connector_config, indent=2)
            else:
                json_str = str(connector_config)
                # Validate JSON
                json.loads(json_str)  # This will raise an exception if invalid
            
            # Save to file
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(json_str)
            
            print(f"💾 Connector configuration saved to: {filepath}")
            return filepath
            
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON generated: {e}")
            raise
        except Exception as e:
            print(f"❌ Failed to save connector: {e}")
            raise
    
    def interactive_generation(self):
        """Interactive mode for generating connectors with user input."""
        print("\n🎯 Welcome to the Simple Connector Generator!")
        print("=" * 60)
        print(f"I've learned from {len(self.learned_templates)} existing templates")
        print("Let's create a custom connector configuration for your app.\n")
        
        try:
            # Get user inputs
            app_name = input("📱 App Name (e.g., 'Salesforce', 'BigCommerce'): ").strip()
            if not app_name:
                print("❌ App name is required")
                return
            
            print("\n🔐 Authentication Types:")
            print("  - OAuth2")
            print("  - API Key")
            print("  - Basic Auth")
            print("  - Bearer Token")
            auth_type = input("🔐 App Auth Type: ").strip()
            if not auth_type:
                print("❌ Auth type is required")
                return
            
            api_docs = input("📚 App's API Documentation (URL or description): ").strip()
            if not api_docs:
                print("❌ API documentation is required")
                return
            
            objects = input("📊 Objects/Data needed (e.g., 'customers', 'contacts'): ").strip()
            if not objects:
                print("❌ Objects specification is required")
                return
            
            print("\n⚙️  Generating your custom connector...")
            print("-" * 50)
            
            # Generate the connector
            result = self.generate_connector(app_name, auth_type, api_docs, objects)
            
            print("\n📄 Generated Connector Configuration:")
            print("=" * 60)
            print(json.dumps(result, indent=2))
            
            # Ask if user wants to save
            save_choice = input("\n💾 Save this configuration to a file? (y/n): ").strip().lower()
            if save_choice in ['y', 'yes']:
                filepath = self.save_generated_connector(result, app_name)
                print("✅ Configuration saved successfully!")
                print(f"📁 File location: {filepath}")
            
        except KeyboardInterrupt:
            print("\n👋 Generation cancelled by user")
        except Exception as e:
            print(f"\n❌ Error during interactive generation: {e}")


def main():
    """Main function to run the simple connector generator."""
    try:
        # Initialize the agent
        generator = SimpleConnectorGeneratorAgent()
        
        # Run interactive generation
        generator.interactive_generation()
        
    except Exception as e:
        print(f"❌ Failed to run connector generator: {e}")


if __name__ == "__main__":
    main()
