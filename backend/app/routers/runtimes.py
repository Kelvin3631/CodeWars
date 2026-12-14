from fastapi import APIRouter

from app.services.code_execution import availability

router = APIRouter(prefix="/api/runtimes", tags=["runtimes"])


@router.get("")
def runtimes():
    """Which languages can be run right now, and where: {python: {available, via}}. No secrets."""
    return availability()
