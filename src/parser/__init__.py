import parser.telex
from urllib.parse import urlparse

async def parse(url: str):
    # https://telex.hu/dokumentum/feliratkozas-hirlevelekre
    domain = urlparse(url).hostname.split(".")[-2]
    pass
