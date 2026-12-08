from parser.shared import Article, Category
from rss_parser import Parser as rssParser
import utils.network as Network

CATEGORIES: dict[str, Category] = {
	"Belföld": Category.BELFOLD,
	"Pénz": Category.ECONOMY,
	"Külföld": Category.KULFOLD,
	"Sport": Category.SPORT,
	"Életmód": Category.LIFESTYLE,
	"Gasztro": Category.GASTRO,
	"After": Category.AFTER,
	"Zacc": Category.FLUFF,
	"Gazdaság": Category.ECONOMY,
	"Észkombájn": Category.FLUFF,
	"Élet": Category.SOCIETY
}
EXCLUDED_CATEGORIES: list[str] = [
	"Szépkilátás",
	"Transtelex",
]
URL_BASE = "https://telex.hu"
RSS_URL = f"{URL_BASE}/rss"

async def parse(url: str) -> Article:

	pass

async def parse_feed() -> list[Article]:
	URL = f"{URL_BASE}/rss"
	async with Network.get(URL, Network.ReturnType.TEXT) as response:
		rss_feed = rssParser.get_soup(response)
	posts = rss_feed.find("channel").find_all("item")
	parsed_posts = []
	for post in posts:
		if post.find("category").text in EXCLUDED_CATEGORIES:
			continue
		parsed_posts.append(await parse(url=post.find('link').text))
	return parsed_posts
