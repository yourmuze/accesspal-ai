"""
alt_text_generator.py
---------------------
AI-модуль для генерации alt-текстов к изображениям.
Модель загружается один раз при старте сервера — быстрые ответы без перезагрузки весов.
"""

import asyncio
from PIL import Image
import torch
from transformers import VisionEncoderDecoderModel, ViTImageProcessor, AutoTokenizer

# === Настройки ===
MODEL_NAME = "nlpconnect/vit-gpt2-image-captioning"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

print("🧠 Инициализация AI-модели ViT-GPT2 (загружается один раз при старте)...")

# === Глобальная загрузка модели на старте процесса ===
MODEL = VisionEncoderDecoderModel.from_pretrained(MODEL_NAME).to(DEVICE)
FEATURE_EXTRACTOR = ViTImageProcessor.from_pretrained(MODEL_NAME)
TOKENIZER = AutoTokenizer.from_pretrained(MODEL_NAME)

# Можно слегка поднастроить генерацию (баланс скорость/качество)
GEN_KW = dict(max_length=16, num_beams=4)

class AltTextGenerator:
    """
    Использует уже загруженную глобальную модель (без повторной инициализации на каждый запрос).
    """

    async def generate(self, image_path: str) -> str:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._generate_sync, image_path)

    def _generate_sync(self, image_path: str) -> str:
        try:
            image = Image.open(image_path).convert("RGB")
            pixel_values = FEATURE_EXTRACTOR(images=[image], return_tensors="pt").pixel_values.to(DEVICE)

            with torch.inference_mode():
                output_ids = MODEL.generate(pixel_values, **GEN_KW)

            caption = TOKENIZER.decode(output_ids[0], skip_special_tokens=True).strip()
            return caption or "image"
        except Exception as e:
            print(f"[AltTextGenerator] Ошибка: {e}")
            return "Не удалось сгенерировать описание."
