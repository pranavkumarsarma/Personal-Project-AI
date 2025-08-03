"""
FastAPI Backend for Custom Connector Generator

This API provides endpoints to generate custom connector configurations
using the AI agent based on user inputs.
"""

import os
import sys
import json
from typing import Dict, Any, Optional
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn
from pathlib import Path

# Add the parent directory to Python path to import our agent
sys.path.append(str(Path(__file__).parent.parent))
from agents.connector_generator_agent import ConnectorGeneratorAgent

# Initialize FastAPI app
app = FastAPI(
    title="Custom Connector Generator API",
    description="Generate custom connector configurations using AI",
    version="1.0.0"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global agent instance
connector_agent: Optional[ConnectorGeneratorAgent] = None

# Request/Response Models
class ConnectorRequest(BaseModel):
    """Request model for connector generation."""
    app_name: str = Field(..., description="Name of the application (e.g., 'Salesforce', 'Custom CRM')")
    auth_type: str = Field(..., description="Authentication type (e.g., 'OAuth2.0', 'API Key', 'Basic Auth')")
    api_documentation: str = Field(..., description="URL or description of API documentation")
    objects_needed: str = Field(..., description="Objects/data needed (e.g., 'Contacts and Leads', 'Products and Orders')")

    class Config:
        schema_extra = {
            "example": {
                "app_name": "Zoho CRM",
                "auth_type": "OAuth2.0",
                "api_documentation": "https://www.zoho.com/crm/developer/docs/api/v2/",
                "objects_needed": "Contacts and Deals"
            }
        }

class ConnectorResponse(BaseModel):
    """Response model for connector generation."""
    success: bool = Field(..., description="Whether the generation was successful")
    message: str = Field(..., description="Status message")
    connector_config: Optional[Dict[str, Any]] = Field(None, description="Generated connector configuration")
    file_path: Optional[str] = Field(None, description="Path where the configuration was saved")

class ErrorResponse(BaseModel):
    """Error response model."""
    success: bool = False
    message: str
    error_type: str
    details: Optional[str] = None

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize the connector generator agent on startup."""
    global connector_agent
    try:
        print("🚀 Initializing Connector Generator Agent...")
        connector_agent = ConnectorGeneratorAgent()
        print("✅ Agent initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize agent: {e}")
        raise

# Health check endpoint
@app.get("/", response_model=Dict[str, str])
async def root():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "message": "Custom Connector Generator API is running",
        "version": "1.0.0"
    }

@app.get("/health", response_model=Dict[str, str])
async def health_check():
    """Detailed health check."""
    global connector_agent
    return {
        "status": "healthy" if connector_agent else "initializing",
        "agent_status": "ready" if connector_agent else "not_ready",
        "templates_learned": str(len(connector_agent.learned_templates)) if connector_agent else "0"
    }

# Main connector generation endpoint
@app.post("/generate-connector", response_model=ConnectorResponse)
async def generate_connector(request: ConnectorRequest):
    """
    Generate a custom connector configuration based on user inputs.
    
    This endpoint takes four inputs:
    - App Name
    - Authentication Type
    - API Documentation
    - Objects/Data needed
    
    Returns the generated JSON connector configuration.
    """
    global connector_agent
    
    if not connector_agent:
        raise HTTPException(
            status_code=503,
            detail="Connector generator agent is not initialized"
        )
    
    try:
        print(f"🔄 Processing request for {request.app_name}...")
        
        # Generate the connector configuration
        connector_config = connector_agent.generate_connector(
            app_name=request.app_name,
            auth_type=request.auth_type,
            api_documentation=request.api_documentation,
            objects_needed=request.objects_needed
        )
        
        # Save the configuration to a file
        file_path = connector_agent.save_generated_connector(
            connector_config=connector_config,
            app_name=request.app_name
        )
        
        return ConnectorResponse(
            success=True,
            message=f"Connector configuration generated successfully for {request.app_name}",
            connector_config=connector_config,
            file_path=file_path
        )
        
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=422,
            detail={
                "success": False,
                "message": "Failed to parse generated JSON",
                "error_type": "json_decode_error",
                "details": str(e)
            }
        )
    
    except Exception as e:
        print(f"❌ Error generating connector: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "message": "Internal server error during connector generation",
                "error_type": "generation_error",
                "details": str(e)
            }
        )

# Get list of learned templates
@app.get("/templates", response_model=Dict[str, Any])
async def get_templates():
    """Get information about learned templates."""
    global connector_agent
    
    if not connector_agent:
        raise HTTPException(
            status_code=503,
            detail="Connector generator agent is not initialized"
        )
    
    templates_info = {}
    for name, template in connector_agent.learned_templates.items():
        templates_info[name] = {
            "type": template.get("type", "unknown"),
            "auth_type": template.get("authDetails", {}).get("authType", "unknown"),
            "api_count": len(template.get("apiList", [])),
            "description": template.get("description", "No description")
        }
    
    return {
        "success": True,
        "total_templates": len(templates_info),
        "templates": templates_info
    }

# Validate connector configuration
@app.post("/validate-connector", response_model=Dict[str, Any])
async def validate_connector(connector_config: Dict[str, Any]):
    """Validate a connector configuration JSON."""
    try:
        required_fields = ["type", "authDetails", "name", "description", "featureKey", "apiList", "integrationPanel"]
        missing_fields = [field for field in required_fields if field not in connector_config]
        
        if missing_fields:
            return {
                "success": False,
                "valid": False,
                "message": f"Missing required fields: {', '.join(missing_fields)}",
                "missing_fields": missing_fields
            }
        
        # Check auth details
        auth_details = connector_config.get("authDetails", {})
        auth_required = ["authType", "keyName", "prefix"]
        auth_missing = [field for field in auth_required if field not in auth_details]
        
        if auth_missing:
            return {
                "success": False,
                "valid": False,
                "message": f"Missing auth fields: {', '.join(auth_missing)}",
                "missing_auth_fields": auth_missing
            }
        
        # Check if first API is sender email-based lookup
        api_list = connector_config.get("apiList", [])
        if not api_list:
            return {
                "success": False,
                "valid": False,
                "message": "No APIs defined in apiList"
            }
        
        first_api = api_list[0]
        first_api_url = first_api.get("url", "")
        if "{{variables.sender_email}}" not in first_api_url:
            return {
                "success": False,
                "valid": False,
                "message": "First API must include sender email-based lookup ({{variables.sender_email}})"
            }
        
        return {
            "success": True,
            "valid": True,
            "message": "Connector configuration is valid",
            "api_count": len(api_list),
            "card_count": len(connector_config.get("integrationPanel", {}).get("cards", []))
        }
        
    except Exception as e:
        return {
            "success": False,
            "valid": False,
            "message": f"Validation error: {str(e)}"
        }

if __name__ == "__main__":
    # Run the API server
    uvicorn.run(
        "connector_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
