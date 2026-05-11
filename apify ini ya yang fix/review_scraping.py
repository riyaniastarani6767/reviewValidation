from base64 import b64decode
from datetime import datetime, timezone
import json
import logging
import time
import uuid
from django.conf import settings
from core.integration.zyte import get_zyte_client


logging = logging.getLogger(__name__)


class ReviewScraper:

    def __init__(self, col_ota_review, property_review_list, ota_property_id, num_reviews, browser_url=None):
        self.ota_property_id = ota_property_id
        self.col_ota_review = col_ota_review
        self.property_review_list = property_review_list
        self.browser_url = browser_url
        self.num_scraped_review = num_reviews
        self.zyte_client = get_zyte_client()
        self.page_size = settings.SCRAPING_DEFAULT_PAGE_SIZE
        self.request_method = settings.SCRAPING_DEFAULT_REQUEST_METHOD
        self.request_cookies = []
        self.bulk_create_review = []
        self.url = ""
        self.req_body = {}
        self.page = 1

    def _send_request(self, additional_headers=[]):
        base_request_header = [{
            "name": "Content-Type",
            "value": "application/json"
        }]

        base_request_params = {
            "url": self.url,
            "httpResponseBody": True,
            "httpRequestMethod": self.request_method,
            "requestCookies": self.request_cookies,
            "customHttpRequestHeaders": base_request_header + additional_headers
        }

        if self.request_method == "POST":
            base_request_params["httpRequestText"] = json.dumps(self.req_body)

        api_response = self.zyte_client.get(base_request_params)
        raw_response = b64decode(api_response["httpResponseBody"])
        return json.loads(raw_response)

    def _set_request_cookies(self, domain):
        api_response = self.zyte_client.get({
            "url": self.browser_url,
            "httpRequestMethod": "GET",
            "httpResponseHeaders": True,
            "httpResponseBody": True,
        })

        headers = api_response["httpResponseHeaders"]
        for header in headers:
            if header["name"] == "set-cookie":
                splitted_value = header["value"].split("=")
                cookie_name = splitted_value[0]
                cookie_value = splitted_value[1].split(";")[0]
                self.request_cookies.append({"name": cookie_name, "value": cookie_value, "domain": domain})

    def _is_review_scraped(self, review_id):
        for review in self.property_review_list:
            if review["ota_review_id"] == review_id:
                return True
        return False

    def _page_delay_and_info(self):
        logging.info(f"{self.log_prefix} Page-{self.page} scraped")
        self.page += 1
        time.sleep(3)

    def insert_scraped_review(self):
        len_review_update = len(self.bulk_create_review)
        if len_review_update > 0:
            self.col_ota_review.insert_many(self.bulk_create_review)
            logging.info(f"{self.log_prefix} Successfully insert {len_review_update} reviews")
        return len_review_update

    def agoda_and_booking(self):
        self.log_prefix = f"[ Agoda & Booking.com({self.ota_property_id}) ]"

        self.url = settings.AGODA_REVIEW_API_URL
        self.req_body = {
            "hotelId": self.ota_property_id,
            "pageSize": self.page_size,
            "sorting": 1,
            "isReviewPage": False,
            "isCrawlablePage": True
        }

        while True:
            self.req_body["page"] = self.page
            response = self._send_request()
            try:
                num_reviews = sum([provider["totalIndex"] for provider in response["providerList"]])
                if num_reviews <= self.num_scraped_review:
                    logging.info(f"{self.log_prefix} Review data is up to date")
                    break

                comments = response["comments"]
                if len(comments) == 0:
                    logging.info(f"{self.log_prefix} Scraping has been successfully completed")
                    logging.info(f"{self.log_prefix} Num review scraped: {len(self.bulk_create_review)}")
                    break

                for comment in comments:
                    text = comment["reviewComments"].strip()
                    pos = comment["reviewPositives"].strip()
                    neg = comment["reviewNegatives"].strip()

                    text = f"{text}. " if (pos or neg) and text else text
                    pos = f"{pos}. " if neg and pos else pos

                    full_review = f"{text}{pos}{neg}"

                    if not self._is_review_scraped(comment["hotelReviewId"]):
                        self.bulk_create_review.append(
                            {
                                "_id": str(uuid.uuid4()),
                                "ota_hotel_id": self.ota_property_id,
                                "ota_review_id": comment["hotelReviewId"],
                                "ota_provider": comment["reviewProviderText"],
                                "ota_review": full_review,
                                "ota_review_en": None,
                                "ota_review_at": datetime.fromisoformat(comment["reviewDate"]),
                                "gpt_upload_at": None,
                                "gpt_batch_id": None,
                                "gpt_retrieve_at": None,
                                "gpt_retrieve_message": None,
                                "created_at": datetime.now(tz=timezone.utc)
                            }
                        )
            except Exception as e:
                logging.error(f"{self.log_prefix} {e}", exc_info=True)
                break
            self._page_delay_and_info()

    def traveloka(self):
        self._set_request_cookies("traveloka.com")

        self.log_prefix = f"[ Traveloka({self.ota_property_id}) ]"
        self.page = 0
        self.page_size = 50
        self.url = settings.TRAVELOKA_REVIEW_API_URL
        self.req_body = {
            "fields": [],
            "data": {
                "hotelReviewSortClientSpec": {
                    "sortType": "TIMESTAMP"
                },
                "ascending": True,
                "reviewLanguage": "ENGLISH",
                "hotelId": self.ota_property_id,
                "top": self.page_size
            },
            "clientInterface": "desktop"
        }
        req_headers = [
            {
                "name": "X-Domain",
                "value": "accomContent"
            },
            {
                "name": "Origin",
                "value": "https://www.traveloka.com"
            }
        ]

        while True:
            self.req_body["data"]["skip"] = self.page * self.page_size
            response = self._send_request(req_headers)
            try:
                num_reviews = int(response["data"]["numReviews"])
                if num_reviews <= self.num_scraped_review:
                    logging.info(f"{self.log_prefix} Review data is up to date")
                    break

                reviews = response["data"]["reviewList"]
                if len(reviews) == 0:
                    logging.info(f"{self.log_prefix} Scraping has been successfully completed")
                    logging.info(f"{self.log_prefix} Num review scraped: {len(self.bulk_create_review)}")
                    break

                for review in reviews:
                    review_text = review["originalReviewText"] or review["reviewText"]

                    if review_text is None:
                        logging.info(f"{self.log_prefix} Review text is empty for reviewId: {review['reviewId']}")
                        continue

                    if not self._is_review_scraped(review["reviewId"]):
                        self.bulk_create_review.append(
                            {
                                "_id": str(uuid.uuid4()),
                                "ota_hotel_id": self.ota_property_id,
                                "ota_review_id": review["reviewId"],
                                "ota_provider": "Traveloka",
                                "ota_review": review_text,
                                "ota_review_en": None,
                                "ota_review_at": datetime.fromtimestamp(int(review["timestamp"]) / 1000),
                                "gpt_upload_at": None,
                                "gpt_batch_id": None,
                                "gpt_retrieve_at": None,
                                "gpt_retrieve_message": None,
                                "created_at": datetime.now(tz=timezone.utc)
                            }
                        )
            except Exception as e:
                logging.error(f"{self.log_prefix} {e}", exc_info=True)
                break
            self._page_delay_and_info()

    def trip(self):
        self.log_prefix = f"[ Trip({self.ota_property_id}) ]"
        self.url = settings.TRIP_REVIEW_API_URL
        self.req_body = {
            "hotelId": self.ota_property_id,
            "pageSize": self.page_size,
            "repeatComment": 1,
            "needStaticInfo": False,
            "functionOptions": [
                "IntegratedTARating",
                "hidePicAndVideoAgg",
                "TripReviewsToServerOnline",
                "IntegratedExpediaList",
                "tripShuffled",
                "taAdvisorCount",
                "filterComment"
            ],
            "orderBy": 1,
            "head": {
                "platform": "PC",
                "cver": "0",
                "group": "meta",
                "locale": "id-ID",
                "timezone": "8",
                "currency": "IDR",
                "pageId": "10320668147",
                "isSSR": False
            }
        }

        while True:
            self.req_body["pageIndex"] = self.page
            response = self._send_request()
            try:
                num_reviews = response["data"]["totalCount"]
                if num_reviews <= self.num_scraped_review:
                    logging.info(f"{self.log_prefix} Review data is up to date")
                    break

                reviews = response["data"].get("commentList", [])
                if len(reviews) == 0:
                    logging.info(f"{self.log_prefix} Scraping has been successfully completed")
                    logging.info(f"{self.log_prefix} Num review scraped: {len(self.bulk_create_review)}")
                    break

                for review in reviews:
                    review_text = review["content"]

                    if review_text is None or review_text == "":
                        logging.info(f"{self.log_prefix} Review text is empty for reviewId: {review['id']}")
                        continue

                    if not self._is_review_scraped(review["id"]):
                        self.bulk_create_review.append(
                            {
                                "_id": str(uuid.uuid4()),
                                "ota_hotel_id": self.ota_property_id,
                                "ota_review_id": review["id"],
                                "ota_provider": "Trip.com",
                                "ota_review": review_text,
                                "ota_review_en": None,
                                "ota_review_at": datetime.fromisoformat(review["createDate"]),
                                "gpt_upload_at": None,
                                "gpt_batch_id": None,
                                "gpt_retrieve_at": None,
                                "gpt_retrieve_message": None,
                                "created_at": datetime.now(tz=timezone.utc)
                            }
                        )
            except Exception as e:
                logging.error(f"{self.log_prefix} {e}", exc_info=True)
                break
            self._page_delay_and_info()

    def tiket_and_expedia(self):
        self._set_request_cookies("tiket.com")

        self.page = 0
        self.log_prefix = f"[ Tiket({self.ota_property_id}) ]"
        self.request_method = "GET"
        req_headers = [{"name": "X-Cookie-Session-V2", "value": "true"}]

        while True:
            self.url = f"{settings.TIKET_REVIEW_API_URL}?page={self.page}&size={self.page_size}&productType=TIXHOTEL&searchType=INVENTORY&inventoryId={self.ota_property_id}&reviewSubmitColumn=REVIEW_DATE&sortDirection=DESC"  # noqa: E501
            response = self._send_request(req_headers)

            try:
                num_reviews = response["data"]["summaryReview"]["totalReview"]
                if num_reviews <= self.num_scraped_review:
                    logging.info(f"{self.log_prefix} Review data is up to date")
                    break

                reviews = response["data"]["userReviews"]["content"]
                if len(reviews) == 0:
                    logging.info(f"{self.log_prefix} Scraping has been successfully completed")
                    logging.info(f"{self.log_prefix} Num review scraped: {len(self.bulk_create_review)}")
                    break

                for review in reviews:
                    ota_provider = "Tiket.com" if review["reviewSource"]["name"] == "TIKET" else "Expedia"

                    review_text = review["comments"][0]["value"]

                    if review_text is None or review_text == "":
                        logging.info(f"{self.log_prefix} Review text is empty for reviewId: {review['submitId']}")
                        continue

                    if not self._is_review_scraped(review["submitId"]):
                        self.bulk_create_review.append(
                            {
                                "_id": str(uuid.uuid4()),
                                "ota_hotel_id": self.ota_property_id,
                                "ota_review_id": review["submitId"],
                                "ota_provider": ota_provider,
                                "ota_review": review_text,
                                "ota_review_en": None,
                                "ota_review_at": datetime.fromtimestamp(review["reviewDate"] / 1000),
                                "gpt_upload_at": None,
                                "gpt_batch_id": None,
                                "gpt_retrieve_at": None,
                                "gpt_retrieve_message": None,
                                "created_at": datetime.now(tz=timezone.utc)
                            }
                        )
            except Exception as e:
                logging.error(f"{self.log_prefix} {e}", exc_info=True)
                break
            self._page_delay_and_info()
