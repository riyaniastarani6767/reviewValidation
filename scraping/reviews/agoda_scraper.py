import requests
import json
import os

PROPERTIES = [
    {"name": "sabandari", "id": 445223},
    {"name": "bucu_view", "id": 270878},
    {"name": "gayatri", "id": 1265992},
    {"name": "arya_villa", "id": 3697621},
]

URL = "https://www.agoda.com/api/gw/review/getReviewComments"

HEADERS = {
    "accept": "*/*",
    "accept-language": "id-id",
    "content-type": "text/plain",
    "origin": "https://www.agoda.com",
    "referer": "https://www.agoda.com/",
    "user-agent": "Mozilla/5.0",

    # 🔥 WAJIB GANTI
    "cookie": "agoda.user.03=UserId=74e7cc81-aa06-4dc8-a5ff-49639b24e247; agoda.prius=PriusID=0&PointsMaxTraffic=Agoda; _ab50group=GroupA; _40-40-20Split=Group40A; FPID=FPID2.2.qEihCueTXG9urKFA1Qt9Spoc%2BdMZ12GWbbgjEzGyfW4%3D.1773196588; agoda.familyMode=Mode=0; agoda.price.01=PriceView=1; _fbp=fb.1.1773196593294.567006614198650608; deviceId=38f4daa9-e069-48be-a7e9-1f8b85b41c7a; agoda.banner=OverlayBanner=1&OverlayBanner%20-%20Promo=1; __gads=ID=c6a4359a4a8a6a5b:T=1776650420:RT=1776653288:S=ALNI_MZ-0JiWt81tTxLwnBUjgL6T-W8WmA; __gpi=UID=0000126dd6e21456:T=1776650420:RT=1776653288:S=ALNI_MZsM9uZvQRmxxTp4P27vamry08adg; _gac_UA-6446424-30=1.1776656901.Cj0KCQjw-pHPBhCdARIsAHXYWP8RixXFHKAb9JIiXJafu4pD3EZxX_6FZ0MuuSwaAU5kddkzHy5duqgaAvc0EALw_wcB; t_pp=MaoLuY42Z0G4W+RC:uABRGTUo111XMCHj4wtS3A==:pArGl+enyF+8TwFC+kkuZCFQ5+D7D4PN2PhBmt7o18sNheO0esqlTXyVoJgBODNxtbPlvyNWXYGjDt+vBjy2Vy1eFnhn1PBxzVfhKaR1NCxFoiSx+ZiNAhjkH2WWpc+nxd+wSaa0OhDnZqZWNStK/+muGIjyKkXn9VX59s1BiZcIDv63ntJCghYkUPpsnrfGb9UHjY3xDDLfxMi4AN3Eec3Aosn750X21TzAgwM7td3NILzduF1MByjQdgYx; ASP.NET_SessionId=zgbiuwiisll4cn2ai3inm4vk; tealiumEnable=true; agoda.search.01=SHist=4$1174443$9249$1$1$1$0$0$1776650435$|2$26638$9249$1$1$1$0$0$1776653334$|4$294523$9249$1$1$1$0$0$$&H=9249|49$47974822|9$445223$270878$1265992$1174443$294523$3697621$294523|0$445223; _gid=GA1.2.916120348.1777449964; __hl=639130684110235145; useCookie=True; token=eyJhbGciOiJFUzI1NiJ9.eyJtIjo2MTAwMzM2NjcsInIiOltdLCJlIjoiTnBacDYvSC4xLS40cSEjY1wiSHU0XS4kZE4wNFUwWDsvVi1pRld0RDtTI3MjRXIucTs4JkxzLDBARytXdV1eVGI5MGdoSWNcIl1iak1RMWctJGpkRkZXJ2taXCJzXlghQ1RGPXFaNSIsInNyYyI6InNyYyIsInN1YiI6ImFMN2JvS2lDUUZLY2JSUWpHd21zNGciLCJqdGkiOiJRRDBGakZ0dVNtSzNNanJWcDFhMGtBIiwiaWF0IjoxNzc3NDQ2NDEwLCJleHAiOjE3ODUyMjI0MTAsIndsdCI6ImYxYTU5MDVmLTk2MjAtNDVlNS05ZDkxLWQyNTFjMDdlMGI0MiIsInMiOjZ9.bvCs4mgdPAn-txvAXFNqF6Y2GQmCHVI-g_WBNdIhaxPTulnHZmtzpxO6tZC9B_Q5yceQU7-rxnQbkPuEhcIG3w; _amb=7BB744795D86D6FBE7E1351E214591F452BAA183CC98EBF62AC92C2E4FAE93D0FCCFB08EC098F8F3C0C305DF99F47D96; FPLC=RS5o3mMBuzdgkXzu5TG%2BZ%2ByRveG2MVbzNYeGb%2FNvzPu7theEh1KDURAxqUUu3E6bSumn%2Fvje0NXZhG7pI1CUl6sjNSnwjxxkuAJ5%2B%2B8oVhqlLNiOTQhRshJe6dFR4g%3D%3D; ab.storage.userId.d999de98-30bc-4346-8124-a15900a101ae=%7B%22g%22%3A%2274e7cc81-aa06-4dc8-a5ff-49639b24e247%22%2C%22c%22%3A1777449976820%2C%22l%22%3A1777449976820%7D; ab.storage.deviceId.d999de98-30bc-4346-8124-a15900a101ae=%7B%22g%22%3A%222ea3f66a-5051-9584-ad73-06e79e711c81%22%2C%22c%22%3A1777449976822%2C%22l%22%3A1777449976822%7D; agoda.mse.01=%7B%22property%22%3A%5B%5D%2C%22activity%22%3A%5B%5D%7D; _gcl_aw=GCL.1777452102.Cj0KCQjw2MbPBhCSARIsAP3jP9x1b6w2f4ZNmO3nuVwtkiDvC5Lqc2pEFRcjUk5aHG7BNDigoYs1PisaAk-7EALw_wcB; agoda.version.03=CookieId=eec2853a-15dc-498e-8c4a-57e2f2387531&DLang=id-id&CurLabel=IDR; agoda.pp.land=0=TVRnME5ERXdOSHcwTkRVeU1qTjhSbUZzYzJVPQ; xsrf_token=CfDJ8Dkuqwv-0VhLoFfD8dw7lYwlYl2L37rhFcG_r6Kawio7I-4Ib-GO1jnvrbUJ11iLWPd8lPkzPOK_M7ccLFFrytgK6-M61jfqmbMYiUiBD8b1E2xn341ChfjUFt3q9cdOdKJjTVXg-McaO8_fF8B-3VE; agoda.consent=ID||2026-04-29 07:42:25Z; _ga=GA1.2.901813483.1773196588; _uetsid=47d3ff6043a211f1893dad206d04047a|1jbejkj|2|g5m|0|2310; _uetvid=1b2316301cf311f1a88ecd4c4a10b720|26npmn|1777452106407|4|1|bat.bing.com/p/conversions/c/o; _gcl_au=1.2.178705858.1773196588; _ga_C07L4VP9DZ=GS2.2.s1777449968$o5$g1$t1777452106$j60$l0$h0; cto_bundle=M3y2TF9vbXVRbEIyaHVaR2l0SSUyQlR6RERXYkNycVNMc3pXRmpvNGxvT3UwV1g3R3Q1MmFsRFpUWFlKNHJhSzlOQWVQZEEzdEJiMjM4b2FNa29lbEhFb09VNDVtQXM1SDBqRnZQVHZqN2dHSGZ2TlpqdERQMHFuUDl0YU52JTJCbVgzanlwVHplcjU2alFMcmYlMkI3Z3k5QTJ5bmZZcGd6V1dDbGk3YVRPVTh4OTJhdGElMkJHJTJGdmd0NW9JVjFPWnNXRFBEbGNJN1ZC; ab.storage.sessionId.d999de98-30bc-4346-8124-a15900a101ae=%7B%22g%22%3A%2290d7b46b-a383-8269-8a39-e0ef960f8d5a%22%2C%22e%22%3A1777453907692%2C%22c%22%3A1777452107689%2C%22l%22%3A1777452107692%7D; agoda.attr.03=ATItems=1844104$04-20-2026 08:59$|1922884$04-20-2026 09:00$a0a8612a-7862-4a04-8268-c9925d8d4ef6|1844104$04-20-2026 09:01$|1922884$04-20-2026 09:48$070f4e05-38a4-46a5-895e-ee29cc4ad66d|1922884$04-29-2026 14:06$662e9abf-381c-4ab5-817a-3729500464f8|1844104$04-29-2026 14:06$|1922884$04-29-2026 14:42$d08b72c5-928f-4234-98f3-a9896327c241|1844104$04-29-2026 14:52$; agoda.landings=1922884|662e9abf-381c-4ab5-817a-3729500464f8||zgbiuwiisll4cn2ai3inm4vk|2026-04-29T14:06:37|True|19----1922884|d08b72c5-928f-4234-98f3-a9896327c241|Cj0KCQjw2MbPBhCSARIsAP3jP9x1b6w2f4ZNmO3nuVwtkiDvC5Lqc2pEFRcjUk5aHG7BNDigoYs1PisaAk-7EALw_wcB|zgbiuwiisll4cn2ai3inm4vk|2026-04-29T14:42:21|True|20----1844104|||zgbiuwiisll4cn2ai3inm4vk|2026-04-29T14:52:00|False|99; agoda.attr.fe=1844104|||zgbiuwiisll4cn2ai3inm4vk|2026-04-29T14:52:00|False|2026-05-29T14:52:00|hJABO0zhtHiZdufH; agoda.analytics=Id=8881562176774505278&Signature=-6300161138637927088&Expiry=1777452720655; _ga_T408Z268D2=GS2.1.s1777449966$o5$g1$t1777452679$j60$l0$h1888038958; utag_main=v_id:019cdac0b1d8000273375be58a0105075004006d00b1f$_sn:5$_se:7$_ss:0$_st:1777454481542$ses_id:1777449960197%3Bexp-session$_pn:6%3Bexp-session; agoda.l2=eyJhbGciOiJIUzM4NCIsInR5cCI6IkpXVCJ9.eyJ1aWQiOiI3NGU3Y2M4MS1hYTA2LTRkYzgtYTVmZi00OTYzOWIyNGUyNDciLCJtaWQiOjYxMDAzMzY2NywibmJmIjoxNzc3NDQ5MTIzLCJleHAiOjE3Nzc0NTA5MjMsImlhdCI6MTc3NzQ0OTEyM30.bgtVoBSdASHXp34kFmWp83wgd672ns82dMPArvULwOYIwo038a18yATmOjUxFgHk; t_rc=dD01NyY4RVREKzFtNlhBM05RWW03RFZRdnBRPTImazVhUlpsME5UK1FzbUFvZXN1ZXVIdz03JlVvYXJPcUNaZ3V6MVVJOHR2WnBpMVE9MiZiT1locUFiUmxqR0czN2pjdUlGQ1hRPTImdWlkPTc0ZTdjYzgxLWFhMDYtNGRjOC1hNWZmLTQ5NjM5YjI0ZTI0Nw==.wdQtdb+Ue528J9lPbaBP7Yd/DLYXTtmdmTV0j/2lbnI="
}


def scrape_property(name, property_id):
    print(f"\n=== Scraping {name} ===")

    output_dir = f"data/raw/reviews/agoda/{name}"
    os.makedirs(output_dir, exist_ok=True)

    all_reviews = []
    page = 1
    MAX_PAGE = 50

    while page <= MAX_PAGE:
        print(f"Fetching page {page}...")

        payload = {
            "propertyId": property_id,
            "page": {"size": 20, "number": page},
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

        response = requests.post(URL, headers=HEADERS, json=payload)

        if response.status_code != 200:
            print("❌ Error:", response.status_code)
            print(response.text)
            break

        data = response.json()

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
                "property": name,
                "source": "agoda",
                "text": r.get("reviewDetail", {}).get("comment", ""),
                "rating": r.get("rating", {}).get("score", ""),
                "date": r.get("reviewDetail", {}).get("date", "")
            })

        page += 1

    # save hasil
    output_path = f"{output_dir}/all_reviews.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_reviews, f, indent=2, ensure_ascii=False)

    print(f"✅ {name} selesai: {len(all_reviews)} reviews")


# RUN ALL
for prop in PROPERTIES:
    scrape_property(prop["name"], prop["id"])

print("\n=== SEMUA SCRAPING SELESAI ===")