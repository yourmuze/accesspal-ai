# workers/tasks.py
from workers.celery_app import celery_app
from core.audit_engine.crawler import AsyncCrawler
from core.audit_engine.checker import WCAGChecker
from core.audit_engine.ml.alt_text_generator import AltTextGenerator
import asyncio

@celery_app.task(bind=True)
def scan_website_task(self, url: str):
    """
    Полный асинхронный аудит сайта:
    краулер → чекер → AI.
    """
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    return loop.run_until_complete(run_audit(url))


async def run_audit(url: str):
    crawler = AsyncCrawler(url)
    pages = await crawler.run()

    checker = WCAGChecker()
    ai = AltTextGenerator()

    for page in pages:
        # Применяем правила
        issues = []
        for img_src in page.get("images", []):
            issues.extend(checker.run("<img src='{}'>".format(img_src)))
        page["issues"] = issues

        # Добавляем AI-alt-тексты
        new_alts = []
        for img in page.get("images", []):
            if not img:
                continue
            caption = await ai.generate(img)  # можно путь или URL
            new_alts.append({"src": img, "suggested_alt": caption})
        page["ai_alts"] = new_alts

    return {"pages_scanned": len(pages), "data": pages}
