#!/usr/bin/env python
"""Entry point for running the Zero Trust backend."""
import uvicorn
import sys

if __name__ == "__main__":
    # Run uvicorn with proper module path
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )
