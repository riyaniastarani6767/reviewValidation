import requests
import json
import os

PROPERTY = "sabandari"
OUTPUT_DIR = f"data/raw/reviews/agoda/{PROPERTY}"
os.makedirs(OUTPUT_DIR, exist_ok=True)

URL = "https://www.agoda.com/api/gw/review/getReviewComments"

headers = {
    "accept": "*/*",
    "accept-language": "id-id",
    "content-type": "text/plain",
    "origin": "https://www.agoda.com",
    "referer": "https://www.agoda.com/id-id/villa-sabandari/hotel/bali-id.html",
    "user-agent": "Mozilla/5.0",

    # 🔥 WAJIB GANTI INI
    "cookie": "agoda.user.03=UserId=74e7cc81-aa06-4dc8-a5ff-49639b24e247; agoda.prius=PriusID=0&PointsMaxTraffic=Agoda; _ab50group=GroupA; _40-40-20Split=Group40A; FPID=FPID2.2.qEihCueTXG9urKFA1Qt9Spoc%2BdMZ12GWbbgjEzGyfW4%3D.1773196588; agoda.familyMode=Mode=0; agoda.price.01=PriceView=1; _fbp=fb.1.1773196593294.567006614198650608; deviceId=38f4daa9-e069-48be-a7e9-1f8b85b41c7a; agoda.banner=OverlayBanner=1&OverlayBanner%20-%20Promo=1; __gads=ID=c6a4359a4a8a6a5b:T=1776650420:RT=1776653288:S=ALNI_MZ-0JiWt81tTxLwnBUjgL6T-W8WmA; __gpi=UID=0000126dd6e21456:T=1776650420:RT=1776653288:S=ALNI_MZsM9uZvQRmxxTp4P27vamry08adg; _gac_UA-6446424-30=1.1776656901.Cj0KCQjw-pHPBhCdARIsAHXYWP8RixXFHKAb9JIiXJafu4pD3EZxX_6FZ0MuuSwaAU5kddkzHy5duqgaAvc0EALw_wcB; _gcl_aw=GCL.1776656910.Cj0KCQjw-pHPBhCdARIsAHXYWP8RixXFHKAb9JIiXJafu4pD3EZxX_6FZ0MuuSwaAU5kddkzHy5duqgaAvc0EALw_wcB; t_pp=MaoLuY42Z0G4W+RC:uABRGTUo111XMCHj4wtS3A==:pArGl+enyF+8TwFC+kkuZCFQ5+D7D4PN2PhBmt7o18sNheO0esqlTXyVoJgBODNxtbPlvyNWXYGjDt+vBjy2Vy1eFnhn1PBxzVfhKaR1NCxFoiSx+ZiNAhjkH2WWpc+nxd+wSaa0OhDnZqZWNStK/+muGIjyKkXn9VX59s1BiZcIDv63ntJCghYkUPpsnrfGb9UHjY3xDDLfxMi4AN3Eec3Aosn750X21TzAgwM7td3NILzduF1MByjQdgYx; ASP.NET_SessionId=zgbiuwiisll4cn2ai3inm4vk; agoda.mse.01=%7B%22property%22%3A%5B%5D%2C%22activity%22%3A%5B%5D%7D; tealiumEnable=true; agoda.version.03=CookieId=eec2853a-15dc-498e-8c4a-57e2f2387531&DLang=id-id&CurLabel=IDR; agoda.search.01=SHist=4$1174443$9249$1$1$1$0$0$1776650435$|2$26638$9249$1$1$1$0$0$1776653334$|4$294523$9249$1$1$1$0$0$$&H=9249|49$47974822|9$445223$270878$1265992$1174443$294523$3697621$294523|0$445223; agoda.attr.03=ATItems=1844104$04-20-2026 08:59$|1922884$04-20-2026 09:00$a0a8612a-7862-4a04-8268-c9925d8d4ef6|1844104$04-20-2026 09:01$|1922884$04-20-2026 09:48$070f4e05-38a4-46a5-895e-ee29cc4ad66d|1922884$04-29-2026 14:06$662e9abf-381c-4ab5-817a-3729500464f8|1844104$04-29-2026 14:06$; agoda.landings=1922884|662e9abf-381c-4ab5-817a-3729500464f8||zgbiuwiisll4cn2ai3inm4vk|2026-04-29T14:06:37|True|19----1922884|662e9abf-381c-4ab5-817a-3729500464f8|Cj0KCQjw2MbPBhCSARIsAP3jP9xWJiz6tQRLlJt1VubzvwlZ4I41wVEG8-_v0RLCQP9khUTTgYKY8VkaArlsEALw_wcB|zgbiuwiisll4cn2ai3inm4vk|2026-04-29T14:06:38|True|20----1844104|||zgbiuwiisll4cn2ai3inm4vk|2026-04-29T14:06:41|False|99; agoda.pp.land=0=TVRnME5ERXdOSHcwTkRVeU1qTjhSbUZzYzJVPQ; xsrf_token=CfDJ8Dkuqwv-0VhLoFfD8dw7lYwE3yfxNi12pZzeIVd8KVxP1Bm7wTIlKk_lCL_YVAsM9tQ-iblu2NiNmPBMjiq0Al8XBke4TVZAKGAoMEfYZvw5VY7BXD_Hm01Pgztrg0bjIlmE5IS-h5I2qP2kmsQKo-4; _gid=GA1.2.916120348.1777449964; __hl=639130684110235145; useCookie=True; token=eyJhbGciOiJFUzI1NiJ9.eyJtIjo2MTAwMzM2NjcsInIiOltdLCJlIjoiTnBacDYvSC4xLS40cSEjY1wiSHU0XS4kZE4wNFUwWDsvVi1pRld0RDtTI3MjRXIucTs4JkxzLDBARytXdV1eVGI5MGdoSWNcIl1iak1RMWctJGpkRkZXJ2taXCJzXlghQ1RGPXFaNSIsInNyYyI6InNyYyIsInN1YiI6ImFMN2JvS2lDUUZLY2JSUWpHd21zNGciLCJqdGkiOiJRRDBGakZ0dVNtSzNNanJWcDFhMGtBIiwiaWF0IjoxNzc3NDQ2NDEwLCJleHAiOjE3ODUyMjI0MTAsIndsdCI6ImYxYTU5MDVmLTk2MjAtNDVlNS05ZDkxLWQyNTFjMDdlMGI0MiIsInMiOjZ9.bvCs4mgdPAn-txvAXFNqF6Y2GQmCHVI-g_WBNdIhaxPTulnHZmtzpxO6tZC9B_Q5yceQU7-rxnQbkPuEhcIG3w; _amb=7BB744795D86D6FBE7E1351E214591F452BAA183CC98EBF62AC92C2E4FAE93D0FCCFB08EC098F8F3C0C305DF99F47D96; agoda.consent=ID||2026-04-29 07:06:51Z; FPLC=RS5o3mMBuzdgkXzu5TG%2BZ%2ByRveG2MVbzNYeGb%2FNvzPu7theEh1KDURAxqUUu3E6bSumn%2Fvje0NXZhG7pI1CUl6sjNSnwjxxkuAJ5%2B%2B8oVhqlLNiOTQhRshJe6dFR4g%3D%3D; _ga=GA1.2.901813483.1773196588; _uetsid=47d3ff6043a211f1893dad206d04047a|1jbejkj|2|g5m|0|2310; cto_bundle=37T6G19vbXVRbEIyaHVaR2l0SSUyQlR6RERXYktGazhXQVdUV3Zqb2V3ZzhTR2FsOURUczRRT2ZJM3o0SFZXYW5VeWlsJTJCYnNDSjQ1cDRJclRBYlNjQ0FCZ0p5U2FjRXFxeE1IemclMkZMcHl3SlVFTjIlMkZOclVIQURvVmh6dERTRU8zckZDa1VIJTJGUEd2N0hBajBZc1RPQyUyRlpMRWFuR2J3Z2tJaDlLJTJCWUY3aldlNXhyeWtqOFVjVmtPSDdvc0Jrc0YxVVdNV1pZcA; _gcl_au=1.2.178705858.1773196588; _ga_C07L4VP9DZ=GS2.2.s1777449968$o5$g1$t1777449975$j53$l0$h0; ab.storage.userId.d999de98-30bc-4346-8124-a15900a101ae=%7B%22g%22%3A%2274e7cc81-aa06-4dc8-a5ff-49639b24e247%22%2C%22c%22%3A1777449976820%2C%22l%22%3A1777449976820%7D; ab.storage.deviceId.d999de98-30bc-4346-8124-a15900a101ae=%7B%22g%22%3A%222ea3f66a-5051-9584-ad73-06e79e711c81%22%2C%22c%22%3A1777449976822%2C%22l%22%3A1777449976822%7D; ab.storage.sessionId.d999de98-30bc-4346-8124-a15900a101ae=%7B%22g%22%3A%22d11363a1-8b43-d80f-1f0f-750980f8d3a9%22%2C%22e%22%3A1777451776827%2C%22c%22%3A1777449976821%2C%22l%22%3A1777449976827%7D; _uetvid=1b2316301cf311f1a88ecd4c4a10b720|26npmn|1777451198994|2|1|bat.bing.com/p/conversions/c/o; agoda.analytics=Id=8881562176774505278&Signature=8309866686080358911&Expiry=1777451260862; _ga_T408Z268D2=GS2.1.s1777449966$o5$g1$t1777451219$j60$l0$h1888038958; utag_main=v_id:019cdac0b1d8000273375be58a0105075004006d00b1f$_sn:5$_se:3$_ss:0$_st:1777453021493$ses_id:1777449960197%3Bexp-session$_pn:3%3Bexp-session; t_rc=dD0yNSY4RVREKzFtNlhBM05RWW03RFZRdnBRPTEmazVhUlpsME5UK1FzbUFvZXN1ZXVIdz00JlVvYXJPcUNaZ3V6MVVJOHR2WnBpMVE9MSZiT1locUFiUmxqR0czN2pjdUlGQ1hRPTEmdWlkPTc0ZTdjYzgxLWFhMDYtNGRjOC1hNWZmLTQ5NjM5YjI0ZTI0Nw==.6waAJDWsbE9aRhf/6YQOQJMmYNqFU/MA9bkgWqmWuHI=; agoda.l2=eyJhbGciOiJIUzM4NCIsInR5cCI6IkpXVCJ9.eyJ1aWQiOiI3NGU3Y2M4MS1hYTA2LTRkYzgtYTVmZi00OTYzOWIyNGUyNDciLCJtaWQiOjYxMDAzMzY2NywibmJmIjoxNzc3NDQ3NjYyLCJleHAiOjE3Nzc0NDk0NjIsImlhdCI6MTc3NzQ0NzY2Mn0.K1ksMR9RrtoyGN7pd6DGXBhxP5_29oJAPbp9R-lA86byIZhtKQAmksoYqCLaKy7A"
}

all_reviews = []
page = 1
MAX_PAGE = 50  # safety biar ga infinite loop

while page <= MAX_PAGE:
    print(f"Fetching page {page}...")

    payload = {
        "propertyId": 445223,
        "page": {
            "size": 20,
            "number": page
        },
        "sort": 5,
        "filter": {
            "reviewProviderId": 332,
            "demographicId": 0,
            "languages": [],
            "rooms": []
        },
        "context": {
            "userSettings": {
                "currencyCode": "IDR",
                "language": "id-id"
            }
        }
    }

    response = requests.post(URL, headers=headers, json=payload)

    if response.status_code != 200:
        print("❌ Error:", response.status_code)
        print(response.text)
        break

    data = response.json()

    # DEBUG page pertama
    if page == 1:
        print("\nDEBUG KEYS:", data.keys())

    # ✅ HANDLE SEMUA VARIASI KEY
    reviews = (
        data.get("reviewComments")
        or data.get("comments")
        or []
    )

    if not reviews:
        print("No more reviews")
        break

    print(f"→ Found {len(reviews)} reviews")

    for r in reviews:
        all_reviews.append({
            "property": PROPERTY,
            "source": "agoda",
            "text": r.get("reviewDetail", {}).get("comment", ""),
            "rating": r.get("rating", {}).get("score", ""),
            "date": r.get("reviewDetail", {}).get("date", "")
        })

    page += 1

# SAVE
output_path = f"{OUTPUT_DIR}/all_reviews.json"

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(all_reviews, f, indent=2, ensure_ascii=False)

print("\n==========================")
print(f"Total reviews collected: {len(all_reviews)}")
print(f"Saved to: {output_path}")