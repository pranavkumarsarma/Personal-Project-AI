#!/usr/bin/env python3
"""
Test script for the Custom Connector Generator API

This script demonstrates how to interact with the API endpoints.
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test the health check endpoint."""
    print("🔍 Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed: {data}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API server. Make sure it's running on port 8000")
        return False

def test_get_templates():
    """Test the templates endpoint."""
    print("\n📚 Testing templates endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/templates")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Templates retrieved: {data['total_templates']} templates found")
            for name, info in data['templates'].items():
                print(f"  - {name}: {info['auth_type']} auth, {info['api_count']} APIs")
            return True
        else:
            print(f"❌ Templates request failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error getting templates: {e}")
        return False

def test_generate_connector():
    """Test the connector generation endpoint."""
    print("\n🚀 Testing connector generation...")
    
    # Test data
    test_request = {
        "app_name": "Test CRM",
        "auth_type": "OAuth2.0",
        "api_documentation": "https://api.testcrm.com/docs",
        "objects_needed": "Contacts and Leads"
    }
    
    try:
        print(f"📤 Sending request: {test_request}")
        response = requests.post(
            f"{BASE_URL}/generate-connector",
            json=test_request,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Connector generated successfully!")
            print(f"📁 File saved to: {data.get('file_path')}")
            
            # Show a preview of the generated config
            config = data.get('connector_config', {})
            print(f"📋 Generated config preview:")
            print(f"  - Type: {config.get('type')}")
            print(f"  - Name: {config.get('name')}")
            print(f"  - Auth: {config.get('authDetails', {}).get('authType')}")
            print(f"  - APIs: {len(config.get('apiList', []))}")
            print(f"  - Cards: {len(config.get('integrationPanel', {}).get('cards', []))}")
            
            return True, data
        else:
            print(f"❌ Generation failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False, None
            
    except Exception as e:
        print(f"❌ Error generating connector: {e}")
        return False, None

def test_validate_connector(connector_config):
    """Test the validation endpoint."""
    print("\n✅ Testing connector validation...")
    
    try:
        response = requests.post(
            f"{BASE_URL}/validate-connector",
            json=connector_config,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('valid'):
                print("✅ Connector configuration is valid!")
                print(f"📊 APIs: {data.get('api_count')}, Cards: {data.get('card_count')}")
            else:
                print(f"❌ Connector validation failed: {data.get('message')}")
            return data.get('valid', False)
        else:
            print(f"❌ Validation request failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error validating connector: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Custom Connector Generator API Test Suite")
    print("=" * 60)
    
    # Test 1: Health check
    if not test_health_check():
        print("\n❌ API server is not running. Please start it first with:")
        print("   python start_api.py")
        return
    
    # Wait a moment for agent initialization
    print("\n⏳ Waiting for agent initialization...")
    time.sleep(2)
    
    # Test 2: Get templates
    test_get_templates()
    
    # Test 3: Generate connector
    success, connector_data = test_generate_connector()
    
    # Test 4: Validate connector (if generation succeeded)
    if success and connector_data:
        connector_config = connector_data.get('connector_config')
        if connector_config:
            test_validate_connector(connector_config)
    
    print("\n🎉 Test suite completed!")

if __name__ == "__main__":
    main()
