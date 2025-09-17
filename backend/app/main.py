"""
Main FastAPI application entrypoint for Image Deblurrer.

This module sets up the FastAPI application with CORS middleware,
includes all routers, and configures the application for image deblurring.
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.routers import deblur
from app.utils.monitoring import setup_logging

# Create uploads directory if it doesn't exist
os.makedirs("uploads", exist_ok=True)

# Initialize FastAPI app
app = FastAPI(
    title="Image Deblurrer API",
    description="A FastAPI backend for image deblurring using Richardson-Lucy algorithm",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Setup logging
setup_logging()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for serving processed images
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include routers
app.include_router(deblur.router, prefix="/deblur", tags=["deblur"])

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Image Deblurrer API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "upload": "/deblur/upload",
            "download": "/deblur/download/{file_id}"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "image-deblurrer"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
