from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import tasks, stats, profile, ai
from .config import settings


# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Taskell API",
    description="Task management application with productivity features",
    version="1.0.0"
)



# CORS middleware for Electron
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to electron app
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(tasks.router)
app.include_router(stats.router)
app.include_router(profile.router)
app.include_router(ai.router)

@app.get("/")
def root():
    return {"message": "Taskell API is running!", "version": "1.0.0", "status": "healthy"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "version": "1.0.0"}