"""
Custom Connector Integration Agent

This agent learns from JSON templates in the templates/ folder and generates
custom connector configurations based on user inputs:
- App Name
- App Auth Type 
- App's API Documentation
- Objects that users want to see

The agent understands the structure of connector templates and creates
new configurations following the same patterns.
"""

import os
import json
import glob
from datetime import datetime
from typing import Dict, Any
from strands import Agent
from strands_tools import http_request, file_read, file_write, memory, think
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
    "authDetails": {
        // For API Key auth:
        "authType": "ApiKey",
        "location": "header",  // "header", "query_params", or "request_body"
        "keyName": "X-Shopify-Access-Token",
        "prefix": ""
        // For OAuth2 auth:
        // "authType": "Oauth2",  // CRITICAL: Must be EXACTLY "Oauth2" (capital O, lowercase a) - NON-NEGOTIABLE
        // "authEndpointUrl": "https://example.com/oauth/authorize", // Should be fetched from the API documentation provided by the user.
        // "tokenEndpointUrl": "https://example.com/oauth/token", // Should be fetched from the API documentation provided by the user.
        // "refreshTokenUrl": "https://example.com/oauth/refresh", // Should be fetched from the API documentation provided by the user.
        // "tokenEndpointUrl": "https://example.com/oauth/token", // Should be fetched from the API documentation provided by the user.
        // "refreshTokenUrl": "https://example.com/oauth/refresh", // Should be fetched from the API documentation provided by the user.
        // "scopes": "read_customers read_orders",// Should be auto filled based on the API documentation as well as the required objects requested by the user
        // "grantType": "authorization_code",
        // "keyName": "Authorization",
        // "prefix": "Bearer ",
        // "metaParams": {
        //     "authEndpoint": {"access_type": "offline", "prompt": "consent"}
        // }
    },
    "name": "Shopify",
    "description": "Integrate with Shopify to access and view your Customer information and Recent Orders easily.",
    "logo": "https://cdn.hiverhq.com/connectors-module/connectors-icons/connector_shopify.svg",
    "featureKey": "ftr-ci-netsuite",  // always have this as featureKey --> "ftr-ci-netsuite", hardcode this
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
                // Example of correct structure:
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
                // WRONG: "response_structure": {"customers": []} - empty arrays
                // RIGHT: Include example data structure as shown above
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
                        "get_customer_information": [ // this is the api key defined at the api list ( based on the objects that are being used )
                        
                            {
                                "key": "first_name",
                                "label": "First Name",
                                "placeholder_value": "{{response.customers[0].first_name}}", // this should be based on the response structure of the api that is being used , should refer the api documentation on how the responses come, it varies for each app.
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
    "base_url_required": true, // these are optional if the base url requires some inputs from the user, depends on the app requested by the user. so refer the api doc of the requested app
    "variables_config": [ //if the base urls are required, then this is the config that will be used to get the base url from the user, other required fields also can come here. 
        {
            "type": "text",
            "name": "baseUrl",
            "label": "Base URL", 
            "placeholder": "https://example.com",
            "tool_tip_title": "Enter the base URL of the API. This will be used as the root URL for all API calls made to the external service.",
            "is_required": true
        }
    ],
    "version": 1 // this will always be 1
}

IMPORTANT URL PATTERN EXAMPLES:
- BigCommerce Pattern: https://api.bigcommerce.com/stores/{store_hash}/v3/customers
  → Fixed base: "https://api.bigcommerce.com", Ask for: "storeHash" variable
  → Use: {{variables.base_url}}/stores/{{variables.store_hash}}/v3/customers
  
- Shopify Pattern: https://{shop}.myshopify.com/admin/api/2023-01/customers.json  
  → Variable base, Ask for: "baseUrl" variable
  → Use: {{variables.base_url}}/admin/api/2023-01/customers.json

- HubSpot Pattern: https://api.hubapi.com/crm/v3/objects/contacts
  → Fixed base: "https://api.hubapi.com", No variables needed (unless custom domain)
  → Use: https://api.hubapi.com/crm/v3/objects/contacts

Like mentioned above, create template based on the baseurl patter

CRITICAL REQUIREMENTS:
1. APIs like Contacts, Accounts etc should try to be loaded based on the sender email filter using {{variables.sender_email}} -- Check how its used in the other templates you have read already.
2. For OAuth2 apps, authType must be EXACTLY "Oauth2" (capital O, lowercase a) - NON-NEGOTIABLE
3. For API Key apps, authType must be "ApiKey" and location must be "header", "query_params", or "request_body"
4. response_structure must ALWAYS be a proper JSON object/dict with realistic example data, NEVER empty arrays
5. outputMaps structure uses snake_case: placeholder_value, deep_link, object_placeholder, is_field_new
6. Use "flat" for single records, "flat_with_list" for arrays
7. DEEP LINK RULE: Deep links (deep_link and object_placeholder) should ONLY be added to the FIRST field of each card, not all fields
8. IMPORTANT - BASE URL PATTERNS:
   - For APIs with FIXED base URLs (like BigCommerce: https://api.bigcommerce.com): Do NOT ask user for baseUrl. Instead, ask for the dynamic part (store_hash, tenant_id, etc.)
   - Example: BigCommerce URLs are https://api.bigcommerce.com/stores/{store_hash}/v3/... - Ask for "storeHash" not "baseUrl"
   - For APIs with VARIABLE base URLs (like Shopify: https://{shop}.myshopify.com): Ask user for the full baseUrl or subdomain
   - Always check API documentation patterns before deciding what to ask from user
8. Always include base_url_required: true and variables_config with appropriate fields based on API structure
9. Field names must use camelCase: authDetails, keyName, requestType, integrationPanel, etc.

VALIDATION RULES THAT MUST BE FOLLOWED:
- authType for OAuth2: Must be exactly "Oauth2" (capital O, lowercase a) - NON-NEGOTIABLE
- response_structure: Must contain realistic example data structures, not empty arrays
- All API endpoints must have proper response_structure examples
- Deep Link Rules:
  * deep_link and object_placeholder should ONLY be added to the first field (priority: 1) of each card
  * Other fields in the same card should NOT have deep_link or object_placeholder properties
- URL Pattern Rules:
  * For fixed base URLs (like BigCommerce), ask for specific variables (storeHash, tenantId, etc.)
  * For variable base URLs (like Shopify), ask for baseUrl
  * Never ask users to input the fixed part of URLs (like https://api.bigcommerce.com)
  * Use {{variables.base_url}} pattern only when base actually varies
  * For APIs with fixed bases, use direct URLs or specific variable patterns

YOUR TASK:
Generate a complete connector configuration JSON following the exact Pydantic model structure above. Analyze the API documentation and create appropriate endpoints and response mappings.
"""

class ConnectorGeneratorAgent:
    """Enhanced agent that generates custom connector configurations with memory, thinking, and learning capabilities."""
    
    def __init__(self):
        """Initialize the enhanced connector generator agent."""
        self.agent = None
        self.templates_dir = "templates"
        self.learned_templates = {}
        self.memory_kb_id = os.getenv("STRANDS_KNOWLEDGE_BASE_ID", "connector-agent-memory")
        self._setup_agent()
        self._learn_templates()
        self._initialize_agent_memory()
    
    def _setup_agent(self):
        """Set up the agent with necessary tools."""
        try:
            # Create agent with basic tools first, try memory tools if available
            basic_tools = [http_request, file_read, file_write]
            
            try:
                # Try to add memory tools if AWS is configured
                enhanced_tools = basic_tools + [memory, think]
                self.agent = Agent(
                    system_prompt=CONNECTOR_GENERATION_SYSTEM_PROMPT,
                    tools=enhanced_tools
                )
                print("✅ Enhanced Connector Generator Agent initialized with memory capabilities")
                
            except Exception as memory_error:
                # Fallback to basic tools if memory fails
                print(f"⚠️  Memory tools unavailable ({str(memory_error)[:50]}...), using basic mode")
                self.agent = Agent(
                    system_prompt=CONNECTOR_GENERATION_SYSTEM_PROMPT,
                    tools=basic_tools
                )
                print("✅ Connector Generator Agent initialized in basic mode")
            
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
    
    def _initialize_agent_memory(self):
        """Initialize agent memory for cross-session learning."""
        try:
            print("🧠 Initializing agent memory system...")
            
            # Store agent initialization in memory
            init_memory = f"""
            Agent Initialization - {datetime.now().isoformat()}
            Type: Connector Generator Agent
            Templates Learned: {len(self.learned_templates)}
            Capabilities: Memory, Thinking, Learning, Template Analysis
            """
            
            self.agent(f"""
            Use the memory tool to store this initialization record:
            {init_memory}
            """)
            
            print("✅ Agent memory system initialized")
            
        except Exception as e:
            print(f"⚠️  Memory initialization skipped: AWS credentials may be expired ({str(e)[:50]}...)")
            print("✅ Agent will work without memory - functionality preserved")
    
    def _learn_from_mistake(self, error_type: str, context: str, error_details: str, solution: str = None):
        """Learn from mistakes and store them in memory for future reference."""
        try:
            mistake_record = f"""
            MISTAKE LEARNED - {datetime.now().isoformat()}
            Error Type: {error_type}
            Context: {context}
            Error Details: {error_details}
            Solution: {solution or 'To be determined'}
            
            This should be avoided in future generations.
            """
            
            # Use the agent to store the mistake in memory
            self.agent(f"""
            Use the memory tool to store this mistake record so I can learn from it:
            {mistake_record}
            """)
            
            print(f"📚 Learned from mistake: {error_type}")
            
        except Exception as e:
            print(f"⚠️  Memory not available for storing mistake: {e}")
            # Continue without storing in memory

    def _recall_similar_experiences(self, context: str) -> str:
        """Quick memory lookup for relevant experiences."""
        try:
            # Simple memory search without complex processing
            response = self.agent(f"Use memory tool to quickly find any relevant past experiences for: {context}")
            return str(response)[:200]  # Limit response length for speed
            
        except Exception as e:
            print(f"⚠️  Memory not available: {e}")
            return "Memory not available - generating without past experiences."
    
    def get_template_analysis(self) -> str:
        """Get analysis of learned templates for context."""
        analysis = "\n=== LEARNED TEMPLATE PATTERNS ===\n"
        
        for name, template in self.learned_templates.items():
            analysis += f"\n{name.upper()}:\n"
            analysis += f"  - Type: {template.get('type', 'unknown')}\n"
            analysis += f"  - Auth: {template.get('authDetails', {}).get('authType', 'unknown')}\n"
            analysis += f"  - APIs: {len(template.get('apiList', []))} endpoints\n"

            # List some key API endpoints
            api_list = template.get('apiList', [])[:3]  # First 3 APIs
            if api_list:
                analysis += "  - Key APIs:\n"
                for api in api_list:
                    analysis += f"    * {api.get('name', 'unknown')} ({api.get('requestType', 'GET')})\n"
        
        return analysis
    
    def generate_connector(self, 
                         app_name: str, 
                         auth_type: str, 
                         api_documentation: str, 
                         objects_needed: str) -> Dict[str, Any]:
        """
        Generate a custom connector configuration using enhanced AI capabilities.
        
        Args:
            app_name: Name of the application (e.g., "Salesforce, Shopify")
            auth_type: Authentication type (e.g., "OAuth2.0", "API Key", OAuth1.0, Basic Auth)
            api_documentation: URL of the Rest API's documentation
            objects_needed: Objects/data the user wants to access (e.g., "Contact or Lead Info")
        
        Returns:
            Dict containing the generated connector configuration
        """
        try:
            print(f"🚀 Generating enhanced connector for {app_name}...")
            print(f"   Auth Type: {auth_type}")
            print(f"   API Docs: {api_documentation}")
            print(f"   Objects: {objects_needed}")
            
            # Step 1: Recall relevant past experiences (quick memory lookup)
            print("🧠 Recalling past experiences...")
            past_experiences = self._recall_similar_experiences(f"{app_name} {auth_type} connector generation")
            
            # Step 2: Generate with enhanced context (skip slow analysis)
            enhanced_prompt = f"""
TASK: Generate a complete connector configuration JSON following the exact Pydantic model structure.

USER INPUTS:
- App Name: {app_name}
- Authentication Type: {auth_type}
- API Documentation: {api_documentation}
- Required Objects/Data: {objects_needed}

PAST EXPERIENCES: {past_experiences}

INSTRUCTIONS:
1. Follow the EXACT JSON structure from the Pydantic model CreateTemplateRequest
2. Set "type" to lowercase version of app name (e.g., "slack", "zoho-crm")
3. Set "name" to proper case app name (e.g., "Slack", "Zoho CRM")
4. Configure authDetails based on auth_type:
   - For OAuth2: authType="Oauth2", include authEndpointUrl, tokenEndpointUrl, refreshTokenUrl, scopes, grantType, metaParams
   - For API Key: authType="ApiKey", location="header", keyName, prefix
5. APIs like Contacts, Accounts etc should try to be loaded based on the sender email filter using {{{{variables.sender_email}}}}
6. Use camelCase for all field names: authDetails, keyName, requestType, integrationPanel, etc.
7. Create proper output_maps with exact structure
8. Use "flat" for single records, "flat_with_list" for arrays
9. Include required fields: base_url_required: true, variables_config with baseUrl, version: 1

CRITICAL: Respond with ONLY the JSON object. No explanations, no markdown, no extra text.
"""
            
            # Generate the connector configuration
            response = self.agent(enhanced_prompt)
            
            # Try to extract JSON from the response
            try:
                # If response is already a dict, return it
                if isinstance(response, dict):
                    print("✅ Enhanced connector configuration generated successfully")
                    self._store_successful_generation(app_name, auth_type, response)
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
                print("✅ Enhanced connector configuration generated successfully")
                self._store_successful_generation(app_name, auth_type, parsed_json)
                return parsed_json
                
            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse JSON from response: {e}")
                self._learn_from_mistake(
                    "JSON_PARSING_ERROR",
                    f"Generating connector for {app_name} with {auth_type} auth",
                    f"JSON parsing failed: {str(e)}",
                    "Need to improve JSON generation instructions"
                )
                
                # Try to get the agent to generate proper JSON with learning
                retry_prompt = f"""
The previous response was not valid JSON. I've learned from this mistake.

Based on past experience, please generate ONLY a valid JSON object for the connector configuration.

Requirements again:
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
                    print("✅ Enhanced connector configuration generated successfully (retry)")
                    self._store_successful_generation(app_name, auth_type, retry_json)
                    return retry_json
                except Exception as retry_e:
                    self._learn_from_mistake(
                        "JSON_RETRY_FAILED",
                        f"Retry for {app_name} connector",
                        f"Retry also failed: {str(retry_e)}",
                        "Need fundamental improvement in JSON generation"
                    )
                    raise ValueError(f"Agent failed to generate valid JSON after retry. Response: {retry_response}") from retry_e
            
            except Exception as e:
                print(f"❌ Unexpected error processing response: {e}")
                self._learn_from_mistake(
                    "PROCESSING_ERROR",
                    f"Processing response for {app_name}",
                    str(e),
                    "Improve response processing logic"
                )
                raise
            
        except Exception as e:
            print(f"❌ Failed to generate connector: {e}")
            self._learn_from_mistake(
                "GENERATION_FAILURE",
                f"Overall generation for {app_name}",
                str(e),
                "Review entire generation process"
            )
            raise
    
    def _store_successful_generation(self, app_name: str, auth_type: str, result: Dict[str, Any]):
        """Store successful generation patterns in memory for future learning."""
        try:
            success_record = f"""
            SUCCESSFUL GENERATION - {datetime.now().isoformat()}
            App Name: {app_name}
            Auth Type: {auth_type}
            Result Size: {len(str(result))} characters
            
            Key patterns that worked:
            - Authentication pattern: {auth_type}
            - Response structure: {result.get('type', 'unknown')}
            - API count: {len(result.get('api_list', []))}
            
            This is a successful pattern to remember and reuse.
            """
            
            self.agent(f"""
            Use the memory tool to store this successful generation pattern:
            {success_record}
            """)
            
        except Exception as e:
            print(f"⚠️  Memory not available for storing success pattern: {e}")
            # Continue without storing in memory
    
    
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
        print("\n🎯 Welcome to the Custom Connector Generator!")
        print("=" * 60)
        print(f"I've learned from {len(self.learned_templates)} existing templates")
        print("Let's create a custom connector configuration for your app.\n")
        
        try:
            # Get user inputs
            app_name = input("📱 App Name (e.g., 'Salesforce', 'Custom CRM'): ").strip()
            if not app_name:
                print("❌ App name is required")
                return
            
            print("\n🔐 Authentication Types:")
            print("  - OAuth2.0 / OAuth2")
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
            
            objects = input("📊 Objects/Data needed (e.g., 'Contacts and Leads', 'Products and Orders'): ").strip()
            if not objects:
                print("❌ Objects specification is required")
                return
            
            print("\n⚙️  Generating your custom connector...")
            print("-" * 50)
            
            # Generate the connector
            result = self.generate_connector(app_name, auth_type, api_docs, objects)
            
            print("\n📄 Generated Connector Configuration:")
            print("=" * 60)
            print(result)
            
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
    """Main function to run the connector generator."""
    try:
        # Initialize the agent
        generator = ConnectorGeneratorAgent()
        
        # Run interactive generation
        generator.interactive_generation()
        
    except Exception as e:
        print(f"❌ Failed to run connector generator: {e}")


if __name__ == "__main__":
    main()
