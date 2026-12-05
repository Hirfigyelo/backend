from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

class Category(StrEnum):
    BELFOLD = "belföld"
    KULFOLD = "külföld"
    SOCIETY = "society"
    SPORT = "sport"
    ECONOMY = "economy"
    FLUFF = "fluff"
    TECH = "tech"
    AFTER = "after"
    GASTRO = "gastro"
    LIFESTYLE = "lifestyle"

@dataclass(slots=True)
class Article:
    title: str
    summary: str
    content: str
    categories: set[Category]
    author: str
    url: str
    published_at: datetime

    async def get_bias(self) -> float:
        pass
