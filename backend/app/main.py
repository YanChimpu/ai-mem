"""
FastAPI application entry point.

Defines the app, middleware, and includes routers.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AI Memo",
    description="AI-powered personal memo assistant via WeChat Mini Program",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "version": "0.1.0"}


# Routers will be registered here:
# from app.routers import chat, auth, memories
# app.include_router(chat.router)
# app.include_router(auth.router)
# app.include_router(memories.router)
