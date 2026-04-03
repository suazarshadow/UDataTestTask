import logging
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

from app.constants import START_URL, DEFAULT_MAX_PAGES
from app.spiders.bmw_cars import BMWCarsSpider

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def run():
    settings = get_project_settings()
    process = CrawlerProcess(settings)

    process.crawl(
        BMWCarsSpider,
        start_url=START_URL,
        max_pages=DEFAULT_MAX_PAGES,
    )
    process.start()


if __name__ == "__main__":
    run()