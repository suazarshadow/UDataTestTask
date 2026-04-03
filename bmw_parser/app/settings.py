BOT_NAME = "bmw_scraper"

SPIDER_MODULES = ["app.spiders"]
NEWSPIDER_MODULE = "app.spiders"

ROBOTSTXT_OBEY = False
TELNETCONSOLE_ENABLED = False

LOG_LEVEL = "INFO"

CONCURRENT_REQUESTS = 8
DOWNLOAD_DELAY = 0.5

TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"

DOWNLOAD_HANDLERS = {
    "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
    "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
}

PLAYWRIGHT_BROWSER_TYPE = "chromium"
PLAYWRIGHT_DEFAULT_NAVIGATION_TIMEOUT = 60_000

ITEM_PIPELINES = {
    "app.pipelines.SQLiteStorePipeline": 300,
}

SQLITE_DB_PATH = "bmw_cars.db"

REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"