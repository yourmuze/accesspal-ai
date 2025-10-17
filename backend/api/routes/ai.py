# api/routes/ai.py
from fastapi import APIRouter, UploadFile
import aiofiles
import os
import uuid
from core.audit_engine.ml.alt_text_generator import AltTextGenerator

router = APIRouter(prefix="/ai", tags=["AI"])

@router.post("/alt-text")
async def generate_alt_text(file: UploadFile):
    """
    Генерирует alt-текст для загруженного изображения.
    """
    filename = f"temp_{uuid.uuid4().hex}.jpg"
    async with aiofiles.open(filename, "wb") as f:
        content = await file.read()
        await f.write(content)

    generator = AltTextGenerator()
    caption = await generator.generate(filename)

    os.remove(filename)
    return {"alt_text": caption}
