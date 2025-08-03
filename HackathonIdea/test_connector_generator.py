#!/usr/bin/env python3
"""
Test script for the Custom Connector Generator Agent
"""

import sys
import os
sys.path.append('/Users/pranav/Desktop/HackathonIdea')

from agents.connector_generator_agent import ConnectorGeneratorAgent

def test_connector_generator():
    """Test the connector generator with sample inputs."""
    print("🧪 Testing Custom Connector Generator Agent")
    print("=" * 60)
    
    try:
        # Initialize the agent
        print("1. Initializing agent...")
        generator = ConnectorGeneratorAgent()
        
        print("2. Testing with sample inputs...")
        
        # Test with sample data
        app_name = "TestCRM"
        auth_type = "OAuth2.0"
        api_docs = "RESTful API with endpoints for contacts, leads, and accounts. Authentication via OAuth2.0. Base URL: https://api.testcrm.com/v1/"
        objects = "Contacts and Leads information"
        
        print(f"   App Name: {app_name}")
        print(f"   Auth Type: {auth_type}")
        print(f"   API Docs: {api_docs}")
        print(f"   Objects: {objects}")
        
        # Generate connector
        result = generator.generate_connector(app_name, auth_type, api_docs, objects)
        
        print("\n3. Generation completed!")
        print("   Preview of generated configuration:")
        print("-" * 40)
        
        # Show first 500 characters of result
        result_str = str(result)
        if len(result_str) > 500:
            print(result_str[:500] + "...")
        else:
            print(result_str)
        
        print("\n✅ Test completed successfully!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False
    
    return True

def test_template_loading():
    """Test template loading functionality."""
    print("\n🧪 Testing Template Loading")
    print("=" * 40)
    
    try:
        generator = ConnectorGeneratorAgent()
        
        print(f"✅ Loaded {len(generator.learned_templates)} templates:")
        for name in generator.learned_templates.keys():
            print(f"   - {name}")
        
        # Show template analysis
        analysis = generator.get_template_analysis()
        print("\n📊 Template Analysis Preview:")
        print(analysis[:800] + "..." if len(analysis) > 800 else analysis)
        
        return True
        
    except Exception as e:
        print(f"❌ Template loading test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Custom Connector Generator Test Suite")
    print("=" * 70)
    
    # Test 1: Template loading
    test1_passed = test_template_loading()
    
    # Test 2: Connector generation
    if test1_passed:
        test2_passed = test_connector_generator()
    else:
        test2_passed = False
    
    # Summary
    print("\n📊 Test Summary:")
    print("=" * 30)
    print(f"Template Loading: {'✅ PASS' if test1_passed else '❌ FAIL'}")
    print(f"Connector Generation: {'✅ PASS' if test2_passed else '❌ FAIL'}")
    
    if test1_passed and test2_passed:
        print("\n🎉 All tests passed! The agent is ready to use.")
        print("\nTo run the interactive generator:")
        print("python3 agents/connector_generator_agent.py")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")

if __name__ == "__main__":
    main()
