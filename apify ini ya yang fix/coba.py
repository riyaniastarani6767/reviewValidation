"""
scraper_sabandari.py
Scrape reviews Villa Sabandari dari Agoda, Booking.com, Traveloka, Trip.com, Tiket.com, Expedia.
Mirip dengan kode mentor tapi tanpa Django dan MongoDB.

Output: data/raw/reviews/{ota}/sabandari/all_reviews.json
Format output:
  {
    "provider": "Agoda",
    "review_id": 12345,
    "rating": null,
    "review": "...",
    "positive": "",
    "negative": "",
    "date": "2024-03-15T00:00:00"
  }

Run:
  pip install httpx python-dotenv
  python scraper_sabandari.py

.env:
  ZYTE_API_KEY=your_key_here
"""

import os
import json
import time
import logging
from base64 import b64decode
from datetime import datetime, timezone

import httpx
from dotenv import load_dotenv

load_dotenv(".env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

ZYTE_API_KEY = os.environ.get("ZYTE_API_KEY", "")
ZYTE_API_URL = "https://api.zyte.com/v1/extract"

AGODA_REVIEW_API_URL    = "https://www.agoda.com/api/cronos/property/review/ReviewComments"
TRAVELOKA_REVIEW_API_URL= "https://www.traveloka.com/api/v2/hotel/getHotelReviews"
TRIP_REVIEW_API_URL     = "https://id.trip.com/restapi/soa2/28537/getHotelComment"
TIKET_REVIEW_API_URL    = "https://www.tiket.com/ms-gateway/tix-review-core/verticalReview/internalReview"

SCRAPING_DEFAULT_PAGE_SIZE      = 100
SCRAPING_DEFAULT_REQUEST_METHOD = "POST"

PROPERTY_NAME = "sabandari"

PROPERTY_IDS = {
    "agoda_booking": 445223,
    "traveloka":     "445223",
    "trip":          687330,
    "tiket":         "villa-sabandari-108001534490312163",
    "expedia":       "8292613",
}

BROWSER_URLS = {
    "traveloka": "https://www.traveloka.com/en-au/hotel/indonesia/villa-sabandari-445223",
    "trip":      "https://id.trip.com/hotels/bali-hotel-detail-687330/villa-sabandari/",
    "tiket":     "https://www.tiket.com/id-id/homes/indonesia/villa-sabandari-108001534490312163",
    "expedia":   "https://www.expedia.co.id/Ubud-Hotels-Villa-Sabandari.h8292613.Hotel-Information",
}


def get_output_path(ota):
    folder = os.path.join("data", "raw", "reviews", ota, PROPERTY_NAME)
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "all_reviews.json")


def save_reviews(ota, reviews):
    path = get_output_path(ota)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(reviews, f, ensure_ascii=False, indent=2)
    logger.info(f"  Saved {len(reviews)} reviews -> {path}")


class ReviewScraper:

    def __init__(self, ota_property_id, browser_url=None):
        self.ota_property_id    = ota_property_id
        self.browser_url        = browser_url
        self.page_size          = SCRAPING_DEFAULT_PAGE_SIZE
        self.request_method     = SCRAPING_DEFAULT_REQUEST_METHOD
        self.request_cookies    = []
        self.scraped_reviews    = []
        self.url                = ""
        self.req_body           = {}
        self.page               = 1
        self.log_prefix         = ""

        if not ZYTE_API_KEY:
            raise ValueError("ZYTE_API_KEY tidak ditemukan di .env")

        self.zyte_client = httpx.Client(
            auth=(ZYTE_API_KEY, ""),
            timeout=120,
        )

    def _send_request(self, additional_headers=[]):
        base_request_header = [{"name": "Content-Type", "value": "application/json"}]

        base_request_params = {
            "url":                      self.url,
            "httpResponseBody":         True,
            "httpRequestMethod":        self.request_method,
            "requestCookies":           self.request_cookies,
            "customHttpRequestHeaders": base_request_header + additional_headers,
        }

        if self.request_method == "POST":
            base_request_params["httpRequestText"] = json.dumps(self.req_body)

        api_response = self.zyte_client.post(ZYTE_API_URL, json=base_request_params)
        api_response.raise_for_status()
        raw_response = b64decode(api_response.json()["httpResponseBody"])

        if not raw_response or raw_response.strip() == b"":
            raise ValueError("Empty response body from server")

        return json.loads(raw_response)

    def _set_request_cookies(self, domain):
        api_response = self.zyte_client.post(ZYTE_API_URL, json={
            "url":                 self.browser_url,
            "httpRequestMethod":   "GET",
            "httpResponseHeaders": True,
            "httpResponseBody":    True,
        })
        api_response.raise_for_status()

        headers = api_response.json().get("httpResponseHeaders", [])
        logger.info(f"  Getting cookies from {domain}...")
        for header in headers:
            if header["name"] == "set-cookie":
                splitted_value = header["value"].split("=")
                cookie_name    = splitted_value[0]
                cookie_value   = splitted_value[1].split(";")[0]
                self.request_cookies.append({"name": cookie_name, "value": cookie_value, "domain": domain})
        logger.info(f"  Got {len(self.request_cookies)} cookies")

    def _page_delay_and_info(self):
        logger.info(f"{self.log_prefix} Page-{self.page} scraped")
        self.page += 1
        time.sleep(3)

    def agoda_and_booking(self):
        self.log_prefix = f"[ Agoda & Booking.com({self.ota_property_id}) ]"
        self.url      = AGODA_REVIEW_API_URL
        self.req_body = {
            "hotelId":        self.ota_property_id,
            "pageSize":       self.page_size,
            "sorting":        1,
            "isReviewPage":   False,
            "isCrawlablePage": True,
        }

        while True:
            self.req_body["page"] = self.page
            response = self._send_request()
            try:
                comments = response["comments"]
                if len(comments) == 0:
                    logger.info(f"{self.log_prefix} Scraping has been successfully completed")
                    logger.info(f"{self.log_prefix} Num review scraped: {len(self.scraped_reviews)}")
                    break

                # Log total dari providerList supaya tahu berapa yang tersedia
                if self.page == 1:
                    try:
                        total = sum(p["totalIndex"] for p in response.get("providerList", []))
                        providers = [(p["name"], p["totalIndex"]) for p in response.get("providerList", [])]
                        logger.info(f"{self.log_prefix} Total available: {total}")
                        for name, count in providers:
                            logger.info(f"{self.log_prefix}   {name}: {count}")
                    except Exception:
                        pass

                for comment in comments:
                    text = comment["reviewComments"].strip()
                    pos  = comment["reviewPositives"].strip()
                    neg  = comment["reviewNegatives"].strip()

                    text = f"{text}. " if (pos or neg) and text else text
                    pos  = f"{pos}. " if neg and pos else pos
                    full_review = f"{text}{pos}{neg}"

                    self.scraped_reviews.append({
                        "provider":  comment["reviewProviderText"],
                        "review_id": comment["hotelReviewId"],
                        "rating":    comment.get("reviewScore"),
                        "review":    full_review,
                        "positive":  comment["reviewPositives"],
                        "negative":  comment["reviewNegatives"],
                        "date":      comment["reviewDate"],
                    })

            except Exception as e:
                logger.error(f"{self.log_prefix} {e}", exc_info=True)
                break
            self._page_delay_and_info()

    def _set_request_cookies_browser(self, domain):
        """Pakai Zyte browser rendering untuk dapat cookies yang valid."""
        logger.info(f"  Getting cookies via browser rendering from {domain}...")
        api_response = self.zyte_client.post(ZYTE_API_URL, json={
            "url":             self.browser_url,
            "browserHtml":     True,
            "requestCookies":  [],
            "httpResponseHeaders": True,
        })
        api_response.raise_for_status()
        resp_data = api_response.json()

        for header in resp_data.get("httpResponseHeaders", []):
            if header["name"].lower() == "set-cookie":
                parts = header["value"].split("=", 1)
                if len(parts) == 2:
                    name  = parts[0].strip()
                    value = parts[1].split(";")[0].strip()
                    self.request_cookies.append({
                        "name":   name,
                        "value":  value,
                        "domain": domain,
                    })
        logger.info(f"  Got {len(self.request_cookies)} cookies via browser")

    def traveloka(self):
        self._set_request_cookies("traveloka.com")

        self.log_prefix  = f"[ Traveloka({self.ota_property_id}) ]"
        self.page        = 0
        self.page_size   = 50
        self.url         = TRAVELOKA_REVIEW_API_URL
        req_headers = [
            {"name": "X-Domain", "value": "accomContent"},
            {"name": "Origin",   "value": "https://www.traveloka.com"},
        ]

        while True:
            self.req_body = {
                "fields": [],
                "data": {
                    "hotelReviewSortClientSpec": {"sortType": "TIMESTAMP"},
                    "ascending":      True,
                    "reviewLanguage": "ALL",
                    "hotelId":        self.ota_property_id,
                    "top":            self.page_size,
                    "skip":           self.page * self.page_size,
                },
                "clientInterface": "desktop",
            }

            response = self._send_request(req_headers)
            try:
                if not response or not response.get("data"):
                    logger.info(f"{self.log_prefix} No data returned")
                    break

                data        = response["data"]
                review_list = data.get("reviews") or data.get("reviewList") or []
                total       = data.get("totalReviews") or data.get("numReviews") or 0

                if self.page == 1:
                    logger.info(f"{self.log_prefix} Total reviews available: {total}")

                if not review_list:
                    logger.info(f"{self.log_prefix} Scraping has been successfully completed")
                    logger.info(f"{self.log_prefix} Num review scraped: {len(self.scraped_reviews)}")
                    break

                for review in review_list:
                    review_text = review.get("originalReviewText") or review.get("reviewText")
                    if not review_text:
                        logger.info(f"{self.log_prefix} Review text is empty for reviewId: {review.get('reviewId')}")
                        continue

                    self.scraped_reviews.append({
                        "provider":  "Traveloka",
                        "review_id": review.get("reviewId"),
                        "rating":    review.get("rating"),
                        "review":    review_text,
                        "positive":  "",
                        "negative":  "",
                        "date":      datetime.fromtimestamp(int(review["timestamp"]) / 1000).isoformat(),
                    })

            except Exception as e:
                logger.error(f"{self.log_prefix} {e}", exc_info=True)
                break
            self._page_delay_and_info()

    def trip(self):
        self.log_prefix = f"[ Trip({self.ota_property_id}) ]"
        self.url        = TRIP_REVIEW_API_URL
        self.req_body   = {
            "hotelId":        self.ota_property_id,
            "pageSize":       self.page_size,
            "repeatComment":  1,
            "needStaticInfo": False,
            "functionOptions": [
                "IntegratedTARating",
                "hidePicAndVideoAgg",
                "TripReviewsToServerOnline",
                "IntegratedExpediaList",
                "tripShuffled",
                "taAdvisorCount",
                "filterComment",
            ],
            "orderBy": 1,
            "head": {
                "platform": "H5",
                "cver":     "0",
                "group":    "trip",
                "locale":   "id-ID",
                "timezone": "8",
                "currency": "IDR",
                "pageId":   "10320668577",
                "isSSR":    False,
            },
        }

        # Trip.com butuh cookies
        self._set_request_cookies("id.trip.com")

        while True:
            self.req_body["pageIndex"] = self.page
            response = self._send_request()
            try:
                reviews = response["data"].get("commentList", [])
                if len(reviews) == 0:
                    logger.info(f"{self.log_prefix} Scraping has been successfully completed")
                    logger.info(f"{self.log_prefix} Num review scraped: {len(self.scraped_reviews)}")
                    break

                for review in reviews:
                    review_text = review["content"]
                    if review_text is None or review_text == "":
                        logger.info(f"{self.log_prefix} Review text is empty for reviewId: {review['id']}")
                        continue

                    self.scraped_reviews.append({
                        "provider":  "Trip.com",
                        "review_id": review["id"],
                        "rating":    review.get("rating"),
                        "review":    review_text,
                        "positive":  "",
                        "negative":  "",
                        "date":      review.get("createDate", ""),
                    })

            except Exception as e:
                logger.error(f"{self.log_prefix} {e}", exc_info=True)
                break
            self._page_delay_and_info()

    def tiket_and_expedia(self):
        self._set_request_cookies("tiket.com")

        self.page           = 0
        self.log_prefix     = f"[ Tiket({self.ota_property_id}) ]"
        self.request_method = "GET"
        req_headers         = [{"name": "X-Cookie-Session-V2", "value": "true"}]

        while True:
            self.url = (
                f"{TIKET_REVIEW_API_URL}"
                f"?productType=TIXHOTEL&reviewSubmitColumn=REVIEW_DATE"
                f"&sortDirection=DESC&searchType=INVENTORY"
                f"&size={self.page_size}&page={self.page}"
                f"&inventoryId={self.ota_property_id}"
            )
            response = self._send_request(req_headers)

            try:
                if not response.get("data"):
                    logger.info(f"{self.log_prefix} No data: {response.get('message', 'unknown')}")
                    break

                reviews = response["data"]["userReviews"]["content"]
                if len(reviews) == 0:
                    logger.info(f"{self.log_prefix} Scraping has been successfully completed")
                    logger.info(f"{self.log_prefix} Num review scraped: {len(self.scraped_reviews)}")
                    break

                for review in reviews:
                    ota_provider = "Tiket.com" if review["reviewSource"]["name"] == "TIKET" else "Expedia"
                    review_text  = review["comments"][0]["value"]

                    if review_text is None or review_text == "":
                        logger.info(f"{self.log_prefix} Review text is empty for reviewId: {review['submitId']}")
                        continue

                    self.scraped_reviews.append({
                        "provider":  ota_provider,
                        "review_id": review["submitId"],
                        "rating":    review.get("rating"),
                        "review":    review_text,
                        "positive":  "",
                        "negative":  "",
                        "date":      datetime.fromtimestamp(review["reviewDate"] / 1000).isoformat(),
                    })

            except Exception as e:
                logger.error(f"{self.log_prefix} {e}", exc_info=True)
                break
            self._page_delay_and_info()


def main():
    logger.info("=" * 55)
    logger.info("SABANDARI REVIEW SCRAPER")
    logger.info("OTA: Agoda | Booking.com | Traveloka | Trip.com | Tiket.com | Expedia")
    logger.info("=" * 55)

    if not ZYTE_API_KEY:
        logger.error("ZYTE_API_KEY tidak ditemukan di .env")
        return

    # Agoda & Booking.com
    logger.info("\n[AGODA & BOOKING.COM]")
    scraper_agoda = ReviewScraper(ota_property_id=PROPERTY_IDS["agoda_booking"])
    scraper_agoda.agoda_and_booking()
    agoda_reviews   = [r for r in scraper_agoda.scraped_reviews if "Agoda" in r["provider"] or "agoda" in r["provider"].lower()]
    booking_reviews = [r for r in scraper_agoda.scraped_reviews if "Booking" in r["provider"] or "booking" in r["provider"].lower()]
    other_reviews   = [r for r in scraper_agoda.scraped_reviews if r not in agoda_reviews and r not in booking_reviews]
    save_reviews("agoda",   agoda_reviews + other_reviews)
    save_reviews("booking", booking_reviews)
    logger.info(f"  Agoda   : {len(agoda_reviews)} reviews")
    logger.info(f"  Booking : {len(booking_reviews)} reviews")

    # Traveloka
    logger.info("\n[TRAVELOKA]")
    scraper_tv = ReviewScraper(
        ota_property_id=PROPERTY_IDS["traveloka"],
        browser_url=BROWSER_URLS["traveloka"],
    )
    try:
        scraper_tv.traveloka()
    except Exception as e:
        logger.error(f"  Traveloka failed: {e}")
    save_reviews("traveloka", scraper_tv.scraped_reviews)
    logger.info(f"  Traveloka: {len(scraper_tv.scraped_reviews)} reviews")

    # Trip.com
    logger.info("\n[TRIP.COM]")
    scraper_trip = ReviewScraper(
        ota_property_id=PROPERTY_IDS["trip"],
        browser_url=BROWSER_URLS["trip"],
    )
    try:
        scraper_trip.trip()
    except Exception as e:
        logger.error(f"  Trip.com failed: {e}")
    save_reviews("trip", scraper_trip.scraped_reviews)
    logger.info(f"  Trip.com : {len(scraper_trip.scraped_reviews)} reviews")

    # Tiket & Expedia (via Tiket API)
    logger.info("\n[TIKET & EXPEDIA]")
    scraper_tiket = ReviewScraper(
        ota_property_id=PROPERTY_IDS["tiket"],
        browser_url=BROWSER_URLS["tiket"],
    )
    try:
        scraper_tiket.tiket_and_expedia()
    except Exception as e:
        logger.error(f"  Tiket/Expedia failed: {e}")
    tiket_reviews   = [r for r in scraper_tiket.scraped_reviews if r["provider"] == "Tiket.com"]
    expedia_reviews = [r for r in scraper_tiket.scraped_reviews if r["provider"] == "Expedia"]
    save_reviews("tiket",   tiket_reviews)
    save_reviews("expedia", expedia_reviews)
    logger.info(f"  Tiket.com: {len(tiket_reviews)} reviews")
    logger.info(f"  Expedia  : {len(expedia_reviews)} reviews")

    # Expedia langsung (via Tiket API dengan property ID Expedia)
    if len(expedia_reviews) == 0:
        logger.info("\n[EXPEDIA - direct ID]")
        scraper_expedia = ReviewScraper(
            ota_property_id=PROPERTY_IDS["expedia"],
            browser_url=BROWSER_URLS["expedia"],
        )
        try:
            scraper_expedia.tiket_and_expedia()
        except Exception as e:
            logger.error(f"  Expedia direct failed: {e}")
        if scraper_expedia.scraped_reviews:
            save_reviews("expedia", scraper_expedia.scraped_reviews)
            logger.info(f"  Expedia direct: {len(scraper_expedia.scraped_reviews)} reviews")
        else:
            logger.info("  Expedia: no reviews found with direct ID either")

    # Summary
    total = (
        len(scraper_agoda.scraped_reviews) +
        len(scraper_tv.scraped_reviews) +
        len(scraper_trip.scraped_reviews) +
        len(scraper_tiket.scraped_reviews)
    )
    logger.info("\n" + "=" * 55)
    logger.info("SUMMARY")
    logger.info("=" * 55)
    logger.info(f"  Agoda + Booking : {len(scraper_agoda.scraped_reviews)}")
    logger.info(f"  Traveloka       : {len(scraper_tv.scraped_reviews)}")
    logger.info(f"  Trip.com        : {len(scraper_trip.scraped_reviews)}")
    logger.info(f"  Tiket + Expedia : {len(scraper_tiket.scraped_reviews)}")
    logger.info(f"\n  Total           : {total}")
    logger.info("\nOutput:")
    for ota in ["agoda", "booking", "traveloka", "trip", "tiket", "expedia"]:
        logger.info(f"  data/raw/reviews/{ota}/{PROPERTY_NAME}/all_reviews.json")
    logger.info("\n[DONE]")


if __name__ == "__main__":
    main()