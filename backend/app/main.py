from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health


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


# Register API routes
app.include_router(
    health.router,
    prefix="/api",
    tags=["Health"]
)


@app.get("/")
def root():
    return {
        "message": "Welcome to Reading Buddy API",
        "status": "running"
    }