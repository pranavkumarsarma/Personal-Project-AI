#!/usr/bin/env python3
"""
Test Script for Custom Connector Generator API

This script demonstrates how to test the API endpoints with various methods:
1. Health check
2. Get templates
3. Generate connector
4. Generate and save connector

Usage:
    python test_api.py
"""

import requests
import json
import time
from typing import Dict, Any

# API Configuration
API_BASE_URL = "http://localhost:8000"
HEADERS = {"Content-Type": "application/json"}

def test_health_check():
    """Test the health check endpoint."""
    print("🏥 Testing Health Check...")
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_get_templates():
    """Test the templates endpoint."""
    print("\n📚 Testing Get Templates...")
    try:
        response = requests.get(f"{API_BASE_URL}/templates")
        print(f"Status Code: {response.status_code}")
        data = response.json()
        print(f"Templates Count: {data.get('total_count', 0)}")
        
        if data.get('templates'):
            print("Available Templates:")
            for template in data['templates']:
                print(f"  - {template['name']}: {template['type']} ({template['auth_type']})")
        
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Get templates failed: {e}")
        return False

def test_generate_connector(test_case: Dict[str, Any]):
    """Test connector generation with a specific test case."""
    print(f"\n🚀 Testing Generate Connector: {test_case['name']}")
    print(f"App: {test_case['data']['app_name']}")
    
    try:
        start_time = time.time()
        response = requests.post(
            f"{API_BASE_URL}/generate-connector",
            headers=HEADERS,
            json=test_case['data']
        )
        end_time = time.time()
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Time: {end_time - start_time:.2f} seconds")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success: {data['message']}")
            print(f"Processing Time: {data.get('processing_time_seconds', 'N/A')} seconds")
            
            # Print basic info about generated config
            if data.get('connector_config'):
                config = data['connector_config']
                print(f"Generated Config Summary:")
                print(f"  - Type: {config.get('type', 'N/A')}")
                print(f"  - Auth Type: {config.get('authDetails', {}).get('authType', 'N/A')}")
                print(f"  - APIs: {len(config.get('apiList', []))}")
                print(f"  - Cards: {len(config.get('integrationPanel', {}).get('cards', []))}")
            
            return True
        else:
            print(f"❌ Failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Generate connector failed: {e}")
        return False

def test_generate_and_save_connector(test_case: Dict[str, Any]):
    """Test connector generation and saving."""
    print(f"\n💾 Testing Generate and Save: {test_case['name']}")
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/generate-and-save",
            headers=HEADERS,
            json=test_case['data']
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success: {data['message']}")
            print(f"File saved to: {data.get('file_path', 'N/A')}")
            return True
        else:
            print(f"❌ Failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Generate and save failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Custom Connector Generator API Test Suite")
    print("=" * 60)
    
    # Test cases
    test_cases = [
        {
            "name": "Zoho CRM Test",
            "data": {
                "app_name": "Zoho CRM",
                "auth_type": "OAuth2",
                "api_documentation": "https://www.zoho.com/crm/developer/docs/api/v2/",
                "objects_needed": "Contacts and Deals"
            }
        },
        {
            "name": "Custom API Key App",
            "data": {
                "app_name": "Custom Analytics",
                "auth_type": "API Key",
                "api_documentation": "Custom analytics API with user data endpoints",
                "objects_needed": "Users and Analytics Data"
            }
        },
        {
            "name": "Stripe Integration",
            "data": {
                "app_name": "Stripe",
                "auth_type": "Bearer Token",
                "api_documentation": "https://stripe.com/docs/api",
                "objects_needed": "Customers and Payments"
            }
        }
    ]
    
    results = {}
    
    # Test 1: Health Check
    results['health'] = test_health_check()
    
    # Test 2: Get Templates
    results['templates'] = test_get_templates()
    
    # Only continue if health check passes
    if not results['health']:
        print("\n❌ Health check failed. Make sure the API server is running!")
        print("Run: python start_api.py")
        return
    
    # Test 3: Generate Connector (first test case only)
    if test_cases:
        results['generate'] = test_generate_connector(test_cases[0])
    
    # Test 4: Generate and Save (second test case)
    if len(test_cases) > 1:
        results['generate_and_save'] = test_generate_and_save_connector(test_cases[1])
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 60)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name.upper()}: {status}")
    
    total_tests = len(results)
    passed_tests = sum(results.values())
    print(f"\nOverall: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed! API is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the API server and try again.")

if __name__ == "__main__":
    main()
