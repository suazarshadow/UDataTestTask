import scrapy
from scrapy import Selector

from app.constants import START_URL, DEFAULT_MAX_PAGES
from app.items import VehicleItem
from app.parsers.vehicle_parser import extract_uvl_ad, map_ad_to_item
from app.utils.url_utils import normalize_vehicle_url
import time


class BMWCarsSpider(scrapy.Spider):
    name = "bmw_used_cars"
    allowed_domains = ["usedcars.bmw.co.uk"]

    def __init__(self, start_url=None, max_pages=DEFAULT_MAX_PAGES, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.start_url = start_url or START_URL
        self.max_pages = int(max_pages)

    def start_requests(self):
        yield scrapy.Request(
            url=self.start_url,
            callback=self.parse_listing,
            meta={
                "playwright": True,
                "playwright_include_page": True,
                "page_num": 1,
            },
        )

    async def parse_listing(self, response):
        page = response.meta["playwright_page"]
        page_num = response.meta["page_num"]

        try:
            await page.wait_for_load_state("domcontentloaded")
            await page.wait_for_timeout(10000)

            html = await page.content()
            sel = Selector(text=html)

            cards = sel.css("div.uvl-c-adverts-list div[data-list-id]")
            self.logger.info("Loaded listing page %s: %s", page_num, response.url)
            self.logger.info("Found advert cards: %s", len(cards))

            #somehow it`s crutial for work
            print(len(cards)) 
            time.sleep(10) 

            for card in cards:
                detail_href = card.css('a[href*="/vehicle/"]::attr(href)').get()
                if not detail_href:
                    continue

                detail_url = normalize_vehicle_url(response.urljoin(detail_href))

                yield scrapy.Request(
                    url=detail_url,
                    callback=self.parse_detail,
                )

            if page_num >= self.max_pages:
                self.logger.info("Reached max_pages=%s", self.max_pages)
                return

            next_page_num = page_num + 1
            next_url = (
                "https://usedcars.bmw.co.uk/result/"
                f"?page={next_page_num}"
                "&size=23&"
            )

            yield scrapy.Request(
                url=next_url,
                callback=self.parse_listing,
                meta={
                    "playwright": True,
                    "playwright_include_page": True,
                    "page_num": next_page_num,
                },
            )

        finally:
            await page.close()

    def parse_detail(self, response):
        ad_data = extract_uvl_ad(response.text)

        if not ad_data:
            self.logger.warning("UVL.AD not found on page: %s", response.url)
            return

        raw_item = map_ad_to_item(ad_data, url=response.url)

        if not raw_item.get("name"):
            self.logger.warning("Empty item on page: %s", response.url)
            return

        item = VehicleItem(**raw_item)

        self.logger.info(
            "Parsed item: registration=%s, name=%s",
            item.get("registration"),
            item.get("name"),
        )

        yield item