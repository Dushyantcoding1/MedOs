from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from app.api.deps import get_current_user
from app.models.user import User
from app.services.voice_service import voice_service
from pydantic import BaseModel
from typing import Optional

router = APIRouter()


class TextCommandRequest(BaseModel):
    text: str


@router.post("/command")
async def process_voice_command(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    """
    Process a voice command audio file.
    Pipeline: Audio → Transcription (Google Speech API) → Command Parsing → Action Routing.
    Returns: transcript, detected action, extracted entities, and voice response text.
    """
    audio_bytes = await file.read()
    if not audio_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Audio file is empty")
    return voice_service.process_voice_command(audio_bytes)


@router.post("/text-command")
async def process_text_command(
    req: TextCommandRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Process a medical voice command from text input (for testing without audio hardware).
    Parses command text and returns structured action + entities.
    Example: 'Open patient Rahul' → action: OPEN_PATIENT, entity: Rahul
    """
    return {"command": voice_service.parse_command(req.text), "mode": "text_input"}
