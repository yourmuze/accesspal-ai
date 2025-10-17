# core/audit_engine/crawler.py
import asyncio
import httpx
from bs4 import BeautifulSoup
from core.audit_engine.checker import WCAGChecker
from urllib.parse import urljoin, urlparse

class AsyncCrawler:
    def __init__(self, base_url: str, max_concurrency: int = 5):
        self.base_url = base_url
        self.visited = set()
        self.results = []
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.lock = asyncio.Lock()  # защищаем общие данные от гонок

    async def fetch_page(self, client: httpx.AsyncClient, url: str):
        try:
            async with self.semaphore:  # ограничиваем количество одновременных запросов
                response = await client.get(url, timeout=10)
                response.raise_for_status()
                return response.text
        except Exception as e:
            print(f"Ошибка при загрузке {url}: {e}")
            return None

    async def parse_page(self, client: httpx.AsyncClient, url: str):
        html = await self.fetch_page(client, url)
        if not html:
            return

        soup = BeautifulSoup(html, "html.parser")

        # Извлекаем изображения
        images = [img.get("src") for img in soup.find_all("img")]

        # Извлекаем заголовки и ссылки
        headers = [h.get_text(strip=True) for h in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])]
        links = [a.get("href") for a in soup.find_all("a", href=True)]

        # Сохраняем результат потоко-безопасно
        checker = WCAGChecker()
        issues = checker.run(html)

        async with self.lock:
            self.results.append({
                "url": url,
                "images": images,
                "headers": headers,
                "links": links,
                "issues": issues
            })

        # Рекурсивный обход внутренних ссылок
        for link in links:
            abs_url = urljoin(self.base_url, link)
            if urlparse(abs_url).netloc == urlparse(self.base_url).netloc and abs_url not in self.visited:
                self.visited.add(abs_url)
                await self.parse_page(client, abs_url)

    async def run(self):
        async with httpx.AsyncClient() as client:
            await self.parse_page(client, self.base_url)
        return self.results
