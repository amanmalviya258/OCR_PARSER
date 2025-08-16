from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from pdf_parser import router as pdf_router

# Create FastAPI instance
app = FastAPI(
    title="FastAPI POC",
    description="A simple FastAPI proof of concept application for PDF parsing",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Include PDF parser router
app.include_router(pdf_router)


# Root endpoint
@app.get("/")
async def root():
    return {"message": "Welcome to FastAPI POC!", "status": "running"}

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "FastAPI POC"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
