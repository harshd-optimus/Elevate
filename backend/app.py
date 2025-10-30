from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import uvicorn
from api import employee_data
from api import career_ladder
from api import query
from services.telemetry_client import telemetry_client


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Create FastAPI app
app = FastAPI(
    title="Text To Video Backend",
    description="API for processing video documents and managing video data",
    version="1.0.0"
)
telemetry_client.log_info('FastAPI instance created...')

telemetry_client.log_info('🔗 Routes registered successfully...')

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers   
    
# app.include_router(content_extraction.router)
# app.include_router(script_generation.router)
# app.include_router(regenerate.router)
app.include_router(employee_data.router)
app.include_router(career_ladder.router)
app.include_router(query.router)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Text To Video Backend API is running"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Text To Video Backend"}


if __name__ == '__main__':
    telemetry_client.log_info(' Starting Uvicorn...')
    uvicorn.run(app, host='0.0.0.0', port=8080)