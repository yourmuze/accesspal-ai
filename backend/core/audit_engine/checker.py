# core/audit_engine/checker.py
from bs4 import BeautifulSoup
from typing import List, Dict

# -----------------------
# Базовый класс правила
# -----------------------
class BaseRule:
    name: str = "Base Rule"
    description: str = "Abstract rule"

    def check(self, soup: BeautifulSoup) -> List[Dict]:
        raise NotImplementedError


# -----------------------
# Правило 1: Проверка alt-тегов
# -----------------------
class AltTextRule(BaseRule):
    name = "Image Alt Text"
    description = "Каждое изображение должно иметь alt-тег"

    def check(self, soup: BeautifulSoup):
        results = []
        for img in soup.find_all("img"):
            if not img.get("alt"):
                results.append({
                    "element": str(img),
                    "message": "Отсутствует alt-тег",
                    "severity": "medium"
                })
        return results


# -----------------------
# Правило 2: Заголовки по порядку
# -----------------------
class HeadingStructureRule(BaseRule):
    name = "Heading Structure"
    description = "Заголовки должны идти по порядку (h1 → h2 → h3...)"

    def check(self, soup: BeautifulSoup):
        results = []
        order = {"h1": 1, "h2": 2, "h3": 3, "h4": 4, "h5": 5, "h6": 6}
        last_level = 0
        for tag in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"]):
            level = order[tag.name]
            if level - last_level > 1:
                results.append({
                    "element": str(tag),
                    "message": f"Нарушена структура заголовков: {tag.name}",
                    "severity": "low"
                })
            last_level = level
        return results


# -----------------------
# Правило 3: Пустые ссылки
# -----------------------
class EmptyLinkRule(BaseRule):
    name = "Empty Links"
    description = "Ссылки не должны быть пустыми"

    def check(self, soup: BeautifulSoup):
        results = []
        for a in soup.find_all("a"):
            if not a.get_text(strip=True):
                results.append({
                    "element": str(a),
                    "message": "Пустая ссылка без текста",
                    "severity": "low"
                })
        return results


# -----------------------
# Движок проверки
# -----------------------
class WCAGChecker:
    def __init__(self):
        self.rules = [AltTextRule(), HeadingStructureRule(), EmptyLinkRule()]

    def run(self, html: str):
        soup = BeautifulSoup(html, "html.parser")
        all_results = []
        for rule in self.rules:
            all_results.extend(rule.check(soup))
        return all_results
