#!/usr/bin/env python3
"""
FastAPI Backend Server for Custom Connector Generator
Provides REST API endpoints for frontend integration
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import json
import os
import sys
import uuid
from datetime import datetime
from dotenv import load_dotenv
import asyncio
import logging

# Add the parent directory to the path to import agents
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.connector_generator_agent import ConnectorGeneratorAgent

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Custom Connector Generator API",
    description="AI-powered API for generating custom connector configurations using Strands Agents",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this to your frontend domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the connector generator agent
connector_agent = None

def get_connector_agent():
    """Initialize and return the connector generator agent."""
    global connector_agent
    if connector_agent is None:
        try:
            connector_agent = ConnectorGeneratorAgent()
            logger.info("Connector generator agent initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize connector agent: {e}")
            raise HTTPException(status_code=500, detail="Failed to initialize AI agent")
    return connector_agent

# Pydantic models for request/response
class ConnectorRequest(BaseModel):
    """Request model for connector generation."""
    app_name: str = Field(..., description="Name of the application (e.g., 'Salesforce')")
    auth_type: str = Field(..., description="Authentication type (e.g., 'OAuth2.0', 'ApiKey', 'Bearer')")
    api_documentation: str = Field(..., description="URL or description of the API documentation")
    objects: List[str] = Field(..., description="List of objects/data to retrieve (e.g., ['Contact', 'Lead'])")
    
    class Config:
        schema_extra = {
            "example": {
                "app_name": "Salesforce",
                "auth_type": "OAuth2.0",
                "api_documentation": "https://developer.salesforce.com/docs/atlas.en-us.api_rest.meta/api_rest/",
                "objects": ["Contact", "Lead"]
            }
        }

class ConnectorResponse(BaseModel):
    """Response model for connector generation."""
    success: bool
    message: str
    connector_config: Optional[Dict[Any, Any]] = None
    generation_id: str
    timestamp: str

class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    timestamp: str
    agent_status: str

class ValidateRequest(BaseModel):
    """Request model for connector validation."""
    connector_config: Dict[Any, Any]

class ValidateResponse(BaseModel):
    """Response model for connector validation."""
    is_valid: bool
    errors: List[str] = []
    warnings: List[str] = []

# API Endpoints

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Custom Connector Generator API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    try:
        agent = get_connector_agent()
        agent_status = "healthy" if agent else "unavailable"
    except Exception:
        agent_status = "error"
    
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow().isoformat(),
        agent_status=agent_status
    )

@app.post("/generate-connector", response_model=ConnectorResponse)
async def generate_connector(request: ConnectorRequest):
    """
    Generate a custom connector configuration based on the provided inputs.
    
    This endpoint takes the four required inputs and uses the AI agent to generate
    a complete connector JSON configuration following the established template structure.
    """
    generation_id = str(uuid.uuid4())
    logger.info(f"Starting connector generation {generation_id} for app: {request.app_name}")
    
    try:
        # Get the agent
        agent = get_connector_agent()
        
        # Create the prompt for the agent
        user_prompt = f"""
        Generate a custom connector configuration with these specifications:
        
        App Name: {request.app_name}
        Authentication Type: {request.auth_type}
        API Documentation: {request.api_documentation}
        Objects to retrieve: {', '.join(request.objects)}
        
        Please analyze the API documentation and create appropriate API endpoints, 
        response structures, and integration panel configurations for the specified objects.
        """
        
        # Generate the connector configuration
        logger.info(f"Invoking AI agent for generation {generation_id}")
        connector_config = await asyncio.to_thread(agent.generate_connector, user_prompt)
        
        # Parse the JSON response
        if isinstance(connector_config, str):
            try:
                connector_config = json.loads(connector_config)
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON response: {e}")
                raise HTTPException(status_code=500, detail="Generated configuration is not valid JSON")
        
        # Save the generated configuration
        output_file = f"generated_connectors/{request.app_name.lower()}_{generation_id[:8]}.json"
        os.makedirs("generated_connectors", exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(connector_config, f, indent=2)
        
        logger.info(f"Successfully generated connector {generation_id} for {request.app_name}")
        
        return ConnectorResponse(
            success=True,
            message=f"Connector configuration generated successfully for {request.app_name}",
            connector_config=connector_config,
            generation_id=generation_id,
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Error generating connector {generation_id}: {str(e)}")
        return ConnectorResponse(
            success=False,
            message=f"Failed to generate connector: {str(e)}",
            connector_config=None,
            generation_id=generation_id,
            timestamp=datetime.utcnow().isoformat()
        )

@app.post("/validate-connector", response_model=ValidateResponse)
async def validate_connector(request: ValidateRequest):
    """
    Validate a connector configuration against the required schema.
    
    This endpoint checks if the provided connector configuration follows
    the correct structure and contains all required fields.
    """
    try:
        config = request.connector_config
        errors = []
        warnings = []
        
        # Required top-level fields
        required_fields = ["type", "name", "authDetails", "description", "apiList", "integrationPanel"]
        for field in required_fields:
            if field not in config:
                errors.append(f"Missing required field: {field}")
        
        # Validate authDetails structure
        if "authDetails" in config:
            auth_details = config["authDetails"]
            auth_required = ["authType", "location"]
            for field in auth_required:
                if field not in auth_details:
                    errors.append(f"Missing required auth field: {field}")
        
        # Validate apiList structure
        if "apiList" in config and isinstance(config["apiList"], list):
            for i, api in enumerate(config["apiList"]):
                api_required = ["name", "keyName", "url", "requestType"]
                for field in api_required:
                    if field not in api:
                        errors.append(f"API item {i}: Missing required field {field}")
        else:
            errors.append("apiList must be a non-empty array")
        
        # Validate integrationPanel structure
        if "integrationPanel" in config:
            panel = config["integrationPanel"]
            if "cards" not in panel:
                errors.append("integrationPanel must contain 'cards' array")
        
        is_valid = len(errors) == 0
        
        return ValidateResponse(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings
        )
        
    except Exception as e:
        logger.error(f"Error validating connector: {str(e)}")
        return ValidateResponse(
            is_valid=False,
            errors=[f"Validation error: {str(e)}"],
            warnings=[]
        )

@app.get("/templates", response_model=Dict[str, Any])
async def get_templates():
    """
    Get all available connector templates.
    
    Returns a list of all template files and their basic information.
    """
    try:
        templates_dir = "templates"
        templates = []
        
        if os.path.exists(templates_dir):
            for filename in os.listdir(templates_dir):
                if filename.endswith('.json'):
                    filepath = os.path.join(templates_dir, filename)
                    try:
                        with open(filepath, 'r') as f:
                            template = json.load(f)
                        
                        templates.append({
                            "filename": filename,
                            "name": template.get("name", "Unknown"),
                            "type": template.get("type", "Unknown"),
                            "authType": template.get("authDetails", {}).get("authType", "Unknown"),
                            "apiCount": len(template.get("apiList", []))
                        })
                    except Exception as e:
                        logger.warning(f"Could not read template {filename}: {e}")
        
        return {
            "templates": templates,
            "count": len(templates)
        }
        
    except Exception as e:
        logger.error(f"Error retrieving templates: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve templates")

@app.get("/templates/{template_name}")
async def get_template(template_name: str):
    """
    Get a specific template by name.
    """
    try:
        template_path = f"templates/{template_name}"
        if not template_name.endswith('.json'):
            template_path += '.json'
        
        if not os.path.exists(template_path):
            raise HTTPException(status_code=404, detail="Template not found")
        
        with open(template_path, 'r') as f:
            template = json.load(f)
        
        return template
        
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Template not found")
    except Exception as e:
        logger.error(f"Error retrieving template {template_name}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve template")

if __name__ == "__main__":
    import uvicorn
    
    # Create necessary directories
    os.makedirs("generated_connectors", exist_ok=True)
    
    # Run the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
