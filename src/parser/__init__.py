import parser.telex
from urllib.parse import urlparse

async def parse_domain(url: str):
	# https://telex.hu/dokumentum/feliratkozas-hirlevelekre
	return urlparse(url).hostname.split(".")[-2]
