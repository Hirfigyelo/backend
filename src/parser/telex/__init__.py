from parser.shared import Article, Category
from rss_parser import Parser as rssParser

CATEGORIES: dict[str, Category] = {
    "Belföld": Category.BELFOLD,
    "Pénz": Category.ECONOMY,
    "Külföld": Category.KULFOLD,
    "Sport": Category.SPORT,
    "Transtelex": Category.FLUFF,
    "Életmód": Category.LIFESTYLE,
    "Gasztro": Category.GASTRO,
    "Szépkilátás": Category.FLUFF,
    "After": Category.AFTER,
    "Zacc": Category.FLUFF,
    "Gazdaság": Category.ECONOMY,
    "Észkombájn": Category.FLUFF,
    "Élet": Category.SOCIETY
}

class Parser:
    @classmethod
    async def parse(cls, url: str) -> Article:

        pass

    @staticmethod
    async def parse_feed() -> list[Article]:
        URL = "https://telex.hu/rss"
        pass
