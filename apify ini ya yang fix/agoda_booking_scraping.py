from base64 import b64decode
import datetime
import json
import logging
from tempfile import NamedTemporaryFile
import time

from django.conf import settings
from pytz import timezone

from core.integration.zyte import get_zyte_client
from core.integration.gpt.gpt4 import (
    periodic_check_gpt_result,
    get_system_prompt,
    upload_batch_review
)
from core.integration.mongodb import get_mongodb_con

logger = logging.getLogger(__name__)

REVIEW_API_URL = "https://www.agoda.com/api/cronos/property/review/ReviewComments"
PAGE_SIZE = 100
SORTING_ID = 1


def extract_review(property_id, last_review_ids):
    req_body = {
        "hotelId": property_id,
        "pageSize": PAGE_SIZE,
        "sorting": SORTING_ID,
        "isReviewPage": False,
        "isCrawlablePage": True
    }
    page = 1
    res_meta = last_review_ids.copy()
    flag = {
        "agoda": False,
        "booking.com": False
    }
    complete = {
        "agoda": False,
        "booking.com": False
    }

    zyte_client = get_zyte_client()
    f = NamedTemporaryFile("w+b")
    while True:
        req_body["page"] = page
        api_response = zyte_client.get({
            "url": REVIEW_API_URL,
            "httpResponseBody": True,
            "httpRequestMethod": "POST",
            "httpRequestText": json.dumps(req_body),
            "customHttpRequestHeaders": [{
                "name": "Content-Type",
                "value": "application/json"
            }]
        })

        raw_response = b64decode(api_response["httpResponseBody"])
        try:
            comments = json.loads(raw_response)["comments"]
            if len(comments) == 0:
                logger.info("Scraping has been successfully completed")
                return res_meta, f

            for comment in comments:
                if complete["agoda"] and complete["booking.com"]:
                    logger.info("Scraping has been successfully completed")
                    return res_meta, f

                provider = comment["reviewProviderText"].lower()

                if complete[provider]:
                    continue

                review_id = comment["hotelReviewId"]
                text = comment["reviewComments"]
                pos = comment["reviewPositives"]
                neg = comment["reviewNegatives"]

                text = f"{text}. " if (pos or neg) and text else text
                pos = f"{pos}. " if neg and pos else pos

                full_review = f"{text}{pos}{neg}"

                if last_review_ids[provider] == review_id:
                    complete[provider] = True
                    continue

                if not flag[provider]:
                    flag[provider] = True
                    res_meta[provider] = review_id

                f.write(json.dumps({
                    "custom_id": f"{provider}-{review_id}",
                    "method": "POST",
                    "url": "/v1/chat/completions",
                    "body": {
                        "model": settings.OPENAI_MODEL_NAME,
                        "temperature": 0.1,
                        "messages": [
                            {
                                "role": "system",
                                "content": get_system_prompt()
                            },
                            {
                                "role": "user",
                                "content": full_review
                            }
                        ]
                    }
                }).encode() + b"\n")
        except json.JSONDecodeError as e:
            logger.error("Failed to parsing data :", e)
            break
        logger.info(f"Page-{page} scraped")
        page += 1
        time.sleep(3)


def push_property_batch_id(batch_id, property_id):
    try:
        db, client = get_mongodb_con()
        col_ota_property = db[settings.MONGO_COLL_OTA_PROPERTY]
        col_ota_property.update_one(
            {"_id": property_id},
            {"$push": {"review_metadata.agoda_and_booking.next_batch_ids": batch_id}}
        )
    except Exception as e:
        logger.error(e, exc_info=True)
    finally:
        client.close()


def update_last_review_ids(property_id, metadata):
    try:
        db, client = get_mongodb_con()
        col_ota_property = db[settings.MONGO_COLL_OTA_PROPERTY]
        col_ota_property.update_one(
            {"_id": property_id},
            {"$set": {"review_metadata.agoda_and_booking.last_review_ids": metadata}}
        )
    except Exception as e:
        logger.error(e, exc_info=True)
    finally:
        client.close()


def scraping_review(scheduler):
    try:
        db, client = get_mongodb_con()
        col_ota_property = db[settings.MONGO_COLL_OTA_PROPERTY]
        properties = col_ota_property.find({})

        for prop in properties:

            property_id = prop["_id"]
            metadata = prop["review_metadata"]["agoda_and_booking"]
            logger.info(f"Scraping {prop['name']} start...")
            last_review_ids = metadata["last_review_ids"]
            ota_property_id = metadata["ota_property_id"]

            last_review_ids_dict = {
                "agoda": last_review_ids["agoda"],
                "booking.com": last_review_ids["booking.com"]
            }

            updated_meta, fs = extract_review(ota_property_id, last_review_ids_dict)

            if updated_meta != last_review_ids_dict:
                try:
                    batch_id = upload_batch_review(fs, property_id)
                    if batch_id:
                        push_property_batch_id(batch_id, property_id)
                        update_last_review_ids(property_id, updated_meta)
                        scheduler.add_job(
                            periodic_check_gpt_result,
                            'date',
                            run_date=datetime.datetime.now(timezone("Asia/Makassar")) + datetime.timedelta(days=1),
                            id="periodic_check_gpt_result_" + str(property_id),
                            replace_existing=True,
                            jobstore="mongo",
                            args=(property_id,),
                            misfire_grace_time=None
                        )
                except Exception:
                    logger.error("Failed to upload and update batch", exc_info=True)
    except Exception as e:
        logger.error(e, exc_info=True)
    finally:
        client.close()
