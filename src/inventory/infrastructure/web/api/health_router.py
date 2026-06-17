"""Health check endpoint."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check():
    """Health check endpoint — returns 200 if the API is running."""
    return {"status": "ok", "message": "Inventory Manager API is running."}
