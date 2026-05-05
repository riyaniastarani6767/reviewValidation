import asyncio
from playwright.async_api import async_playwright
import json
import os

PROPERTIES = [
    {
        "name": "sabandari",
        "url": "https://www.booking.com/hotel/id/villa-sabandari-ubud.html?lang=en-us"
    },
    {
        "name": "arya_villa",
        "url": "https://www.booking.com/hotel/id/arya-villas-ubud.id.html?lang=en-us"
    },
    {
        "name": "bucu_view",
        "url": "https://www.booking.com/hotel/id/bucu-view-bungalows.id.html?lang=en-us"
    },
    {
        "name": "gayatri",
        "url": "https://www.booking.com/hotel/id/gayatri-bungalows-2.id.html?lang=en-us"
    }
]


async def scrape_property(page, name, url):
    print(f"\n=== Scraping {name} ===")

    output_dir = f"data/raw/reviews/booking/{name}"
    os.makedirs(output_dir, exist_ok=True)

    # 🔥 buka langsung tab review
    review_url = url + "#tab-reviews"

    await page.goto(review_url, timeout=60000)
    await page.wait_for_timeout(6000)

    # 🔥 scroll supaya review muncul
    for _ in range(5):
        await page.mouse.wheel(0, 3000)
        await page.wait_for_timeout(2000)

    all_reviews = []
    page_num = 1

    while True:
        print(f"Page {page_num}")

        await page.wait_for_timeout(3000)

        # 🔥 selector fallback (baru + lama)
        reviews = await page.query_selector_all(
            "div[data-testid='review-card'], li.review_item"
        )

        if not reviews:
            print("No reviews found → stop")
            break

        print(f"→ Found {len(reviews)} reviews")

        for r in reviews:
            try:
                text = await r.inner_text()
            except:
                text = ""

            all_reviews.append({
                "property": name,
                "source": "booking",
                "text": text.strip()
            })

        # 🔥 pagination (dua kemungkinan)
        next_button = await page.query_selector(
            "button[aria-label='Next page'], a.paging-next"
        )

        if not next_button:
            print("No next button → selesai")
            break

        try:
            disabled = await next_button.get_attribute("disabled")
            if disabled:
                print("Last page")
                break

            await next_button.click()
            await page.wait_for_timeout(5000)

        except:
            print("Next gagal → stop")
            break

        page_num += 1

    # save
    with open(f"{output_dir}/all_reviews.json", "w", encoding="utf-8") as f:
        json.dump(all_reviews, f, indent=2, ensure_ascii=False)

    print(f"✅ {name} selesai: {len(all_reviews)} reviews")


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()

        for prop in PROPERTIES:
            await scrape_property(page, prop["name"], prop["url"])

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())