#!/usr/bin/env python3
"""
Test script to verify Strands Agents setup and requirements
"""

import os
import sys
from dotenv import load_dotenv

def test_imports():
    """Test if all required packages are installed."""
    print("🔍 Testing package imports...")
    
    try:
        import strands
        print("✅ strands imported successfully")
        print(f"   Version: {getattr(strands, '__version__', 'unknown')}")
    except ImportError as e:
        print(f"❌ Failed to import strands: {e}")
        return False
    
    try:
        from strands import Agent
        print("✅ Agent class imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import Agent: {e}")
        return False
    
    try:
        import strands_tools
        print("✅ strands_tools imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import strands_tools: {e}")
        return False
    
    try:
        from strands_tools import http_request
        print("✅ http_request tool imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import http_request: {e}")
        return False
    
    try:
        import boto3
        print("✅ boto3 imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import boto3: {e}")
        return False
    
    return True

def test_environment():
    """Test environment configuration."""
    print("\n🔧 Testing environment configuration...")
    
    # Load .env file
    load_dotenv()
    
    # Check AWS credentials
    aws_region = os.getenv('AWS_REGION')
    aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')
    aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
    
    print(f"AWS_REGION: {'✅ Set' if aws_region else '❌ Not set'}")
    print(f"AWS_ACCESS_KEY_ID: {'✅ Set' if aws_access_key and aws_access_key != 'your_aws_access_key_here' else '❌ Not set or placeholder'}")
    print(f"AWS_SECRET_ACCESS_KEY: {'✅ Set' if aws_secret_key and aws_secret_key != 'your_aws_secret_key_here' else '❌ Not set or placeholder'}")
    
    # Check GitHub token
    github_token = os.getenv('GITHUB_TOKEN')
    print(f"GITHUB_TOKEN: {'✅ Set' if github_token and github_token != 'your_github_personal_access_token_here' else '❌ Not set or placeholder'}")
    
    # Check model configuration
    model_provider = os.getenv('DEFAULT_MODEL_PROVIDER', 'bedrock')
    model_name = os.getenv('DEFAULT_MODEL_NAME')
    print(f"DEFAULT_MODEL_PROVIDER: {model_provider}")
    print(f"DEFAULT_MODEL_NAME: {model_name}")
    
    return all([aws_region, aws_access_key, aws_secret_key])

def test_basic_agent():
    """Test creating a basic agent."""
    print("\n🤖 Testing basic agent creation...")
    
    try:
        from strands import Agent
        
        # Create a simple agent
        agent = Agent(
            system_prompt="You are a helpful assistant. Respond with 'Hello, Strands Agents is working!'"
        )
        
        print("✅ Agent created successfully")
        
        # Test a simple interaction (this might fail without proper credentials)
        try:
            response = agent("Say hello")
            print(f"✅ Agent response: {response}")
            return True
        except Exception as e:
            print(f"⚠️  Agent created but couldn't get response (likely needs AWS credentials): {e}")
            return False
            
    except Exception as e:
        print(f"❌ Failed to create agent: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Strands Agents Setup Test")
    print("=" * 50)
    
    # Test imports
    imports_ok = test_imports()
    
    # Test environment
    env_ok = test_environment()
    
    # Test basic agent (only if imports are OK)
    agent_ok = False
    if imports_ok:
        agent_ok = test_basic_agent()
    
    print("\n📊 Summary:")
    print("=" * 50)
    print(f"Package Installation: {'✅ PASS' if imports_ok else '❌ FAIL'}")
    print(f"Environment Config:   {'✅ PASS' if env_ok else '❌ NEEDS SETUP'}")
    print(f"Agent Creation:       {'✅ PASS' if agent_ok else '❌ NEEDS AWS CREDS' if imports_ok else '❌ BLOCKED'}")
    
    if not imports_ok:
        print("\n❌ Please install required packages:")
        print("   pip install strands-agents strands-agents-tools python-dotenv boto3")
    
    if not env_ok:
        print("\n❌ Please configure your .env file with:")
        print("   - AWS credentials (for Bedrock)")
        print("   - GitHub token (for naming agent)")
    
    if imports_ok and not agent_ok:
        print("\n⚠️  Basic setup is complete, but you need AWS credentials to use Bedrock models")
        print("   Alternative: Configure other model providers (OpenAI, Anthropic, Ollama)")

if __name__ == "__main__":
    main()
