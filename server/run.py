import uvicorn
import sys
import os

if __name__ == "__main__":
    # Get the directory where this file is located
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Add current directory to Python path
    sys.path.insert(0, current_dir)
    
    print(f"Starting FastAPI server from {current_dir}")
    
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
        log_level="info",
        access_log=True
    )