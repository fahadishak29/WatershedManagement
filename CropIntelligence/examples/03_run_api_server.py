"""
Example 3: Run the Standalone Crop Intelligence Microservice.

Starts a production-ready FastAPI REST API with interactive Swagger docs on port 8001.
"""

import uvicorn
from crop_intelligence.api.app import app

def main():
    print("\nStarting Crop Intelligence Microservice on http://localhost:8001 ...")
    print("Interactive Swagger UI: http://localhost:8001/docs")
    print("ReDoc API Docs:         http://localhost:8001/redoc\n")
    uvicorn.run(app, host="0.0.0.0", port=8001)

if __name__ == "__main__":
    main()
