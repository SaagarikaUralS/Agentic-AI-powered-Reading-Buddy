from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, projects, documents, reading, progress


app = FastAPI(
    title="Reading Buddy API",
    description="Backend services for the Reading Buddy desktop application.",
    version="0.1.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:1420"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health routes
app.include_router(
    health.router,
    prefix="/api",
    tags=["Health"]
)


# Project routes
app.include_router(
    projects.router,
    prefix="/api/projects",
    tags=["Projects"]
)


# Document routes
app.include_router(
    documents.router,
    prefix="/api/documents",
    tags=["Documents"]
)

# Reading routes
app.include_router(
    reading.router,
    prefix="/api",
    tags=["Reading"]
)

# Progress routes
app.include_router(
    progress.router, 
    prefix="/api", 
    tags=["Reading Progress"]
)


@app.get("/")
def root():
    return {
        "message": "Welcome to Reading Buddy API",
        "status": "running"
    }