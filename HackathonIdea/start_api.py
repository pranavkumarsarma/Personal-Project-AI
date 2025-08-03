#!/usr/bin/env python3
"""
Start the Custom Connector Generator API Server

This script starts the FastAPI server for the connector generator API.
"""

import uvicorn
import os
import sys
from pathlib import Path

def main():
    """Start the API server."""
    print("🚀 Starting Custom Connector Generator API...")
    print("=" * 60)
    
    # Ensure we're in the right directory
    api_dir = Path(__file__).parent / "api"
    os.chdir(str(Path(__file__).parent))
    
    print(f"📁 Working directory: {os.getcwd()}")
    print(f"🌐 Server will be available at:")
    print(f"   - Local: http://localhost:8000")
    print(f"   - Network: http://0.0.0.0:8000") 
    print(f"   - External: http://192.168.1.207:8000")
    print(f"📖 API Documentation: http://localhost:8000/docs")
    print(f"🔧 ReDoc Documentation: http://localhost:8000/redoc")
    print(f"🌍 For external systems, use: http://192.168.1.207:8000")
    print("=" * 60)
    
    try:
        # Start the server
        uvicorn.run(
            "api.connector_api:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
