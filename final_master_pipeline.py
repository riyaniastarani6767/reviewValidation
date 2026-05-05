# """
# final_master_pipeline.py
# Hotel Claim Validation — Complete Pipeline

# Output:
#   data/processed/claims.json
#   data/processed/claim_validation.json
#   data/processed/report.md

# Run:
#   python final_master_pipeline.py
# """

# import json, re, os
# from pathlib import Path
# from collections import defaultdict

# # ──────────────────────────────────────────
# # CONFIG
# # ──────────────────────────────────────────
# BASE_DIR     = Path(__file__).parent
# WEBSITES_DIR = BASE_DIR / "data" / "raw" / "websites"
# REVIEWS_DIR  = BASE_DIR / "data" / "raw" / "reviews"
# OUTPUT_DIR   = BASE_DIR / "data" / "processed"
# OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# PROPERTIES = ["sabandari", "arya_villa", "bucu_view", "gayatri"]

# WEBSITE_FILES = {
#     "sabandari":  WEBSITES_DIR / "sabandari"  / "sabandari_full.md",
#     "arya_villa": WEBSITES_DIR / "arya_villa" / "aryaVilla_full.md",
#     "bucu_view":  WEBSITES_DIR / "bucu_view"  / "bucuviewresort_full.md",
#     "gayatri":    WEBSITES_DIR / "gayatri"    / "gayatriubud_full.md",
# }

# # ──────────────────────────────────────────
# # KEYWORD LISTS
# # ──────────────────────────────────────────
# GENERAL_KEYWORDS = [
#     "air conditioned", "air conditioning", "air-conditioned",
#     "wifi", "wi-fi", "wireless internet", "wireless",
#     "hairdryer", "hair dryer", "hair-dryer",
#     "television", "minibar", "mini bar", "mini-bar",
#     "bathrobe", "bathrobes", "room safe", "safe deposit",
#     "telephone", "telepon", "idd telephone",
#     "towel", "handuk", "linen", "hot water",
#     "shower", "toilet", "bathroom", "kamar mandi",
#     "desk", "wardrobe", "ceiling fan",
#     "laundry", "iron", "ironing board",
# ]

# SPECIFIC_KEYWORDS = [
#     "infinity pool", "rice field", "sawah", "rice paddy", "rice terrace",
#     "view", "pemandangan", "spa", "massage", "pijat", "treatment", "wellness",
#     "yoga", "meditation", "meditasi", "cooking class", "cooking experience",
#     "floating breakfast", "breakfast", "sarapan",
#     "restaurant", "dining", "cafe",
#     "shuttle", "transport", "transfer", "free transfer", "free shuttle",
#     "tour", "excursion", "activity",
#     "balinese", "traditional", "culture",
#     "garden", "taman", "jungle",
#     "location", "lokasi", "walking distance", "jalan kaki",
#     "ubud center", "ubud market", "central ubud",
#     "private pool", "villa", "afternoon tea", "welcome drink",
#     "fruit basket", "pool",
#     "bicycle", "bike", "airport", "pickup",
#     "boutique", "architect", "design", "stone", "wooden",
#     "service", "staff", "pelayanan", "personal service",
# ]

# POSITIVE_WORDS = [
#     "great", "good", "excellent", "amazing", "wonderful", "fantastic",
#     "beautiful", "perfect", "lovely", "superb", "outstanding", "exceptional",
#     "awesome", "brilliant", "impressive", "stunning", "breathtaking",
#     "clean", "comfortable", "cozy", "spacious", "nice", "pleasant",
#     "friendly", "helpful", "attentive", "professional", "warm",
#     "delicious", "tasty", "fresh", "generous", "copious",
#     "highly recommend", "recommend", "loved", "enjoyed", "love",
#     "fabulous", "terrific", "spectacular", "magnificent",
#     "bagus", "bersih", "nyaman", "indah", "luar biasa", "sempurna",
#     "enak", "memuaskan", "ramah", "terbaik", "senang", "menikmati",
#     "worth", "value", "liked", "impressed", "satisfied",
# ]

# NEGATIVE_WORDS = [
#     "bad", "poor", "terrible", "horrible", "awful", "disappointing",
#     "not working", "broken", "dirty", "slow", "noisy",
#     "rude", "unfriendly", "unhelpful", "unprofessional",
#     "overpriced", "expensive", "not worth", "waste",
#     "not clean", "smelly", "moldy", "bugs", "insects",
#     "cold food", "tiny", "cramped", "dark",
#     "no hot water", "no wifi", "no ac",
#     "rusak", "kotor", "lambat", "jelek", "buruk", "kecewa",
#     "tidak bersih", "tidak nyaman", "sempit",
#     "not recommend", "would not recommend", "avoid",
#     "complaint", "issue", "problem", "unfortunately",
#     "missing", "not available", "tidak ada", "kekurangan",
# ]


# # ──────────────────────────────────────────
# # STEP 1: EXTRACT & CLEAN CLAIMS FROM MARKDOWN
# # ──────────────────────────────────────────
# def clean_text(text: str) -> str:
#     text = re.sub(r'https?://\S+', '', text)
#     text = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', text)
#     text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)
#     text = re.sub(r'\*{1,3}([^*]+)\*{1,3}', r'\1', text)
#     text = re.sub(r'^#{1,6}\s*', '', text, flags=re.MULTILINE)
#     text = re.sub(r'<[^>]+>', '', text)
#     text = re.sub(r'[_~`|\\]', '', text)
#     text = re.sub(r'data:image/\S+', '', text)
#     text = re.sub(r'\s+', ' ', text).strip()
#     return text


# def is_valid_claim(text: str) -> bool:
#     if len(text) < 8 or len(text) > 200:
#         return False
#     skip_patterns = [
#         r'^\d+$', r'^[^a-zA-Z]*$',
#         r'skip to', r'go to top', r'page load',
#         r'cookie', r'consent', r'privacy policy',
#         r'accept all', r'reject all',
#         r'click here', r'learn more', r'read more',
#         r'view details', r'check availability', r'book now',
#         r'explore more', r'discover more',
#         r'ages \d+', r'adults?$', r'children$', r'infants?$',
#         r'check in', r'check out', r'promo code',
#         r'hotel response', r'helpful', r'not helpful',
#         r'reviewed:', r'scored \d+', r'nights?\s*·',
#         r'continue reading',
#         r'svg', r'xmlns', r'viewbox',
#         r'source:', r'^https?',
#         r'^villa sabandari$', r'^bucu view$', r'^arya villa$', r'^gayatri$',
#         r'elementor', r'duration\s*never',
#         r'please enable', r'js$',
#     ]
#     text_lower = text.lower()
#     return not any(re.search(p, text_lower) for p in skip_patterns)


# def extract_claims_from_markdown(filepath: Path) -> list:
#     content = filepath.read_text(encoding='utf-8', errors='ignore')
#     candidates = set()

#     for line in content.split('\n'):
#         line = line.strip()

#         # Heading
#         m = re.match(r'^#{1,6}\s+(.+)$', line)
#         if m:
#             cleaned = clean_text(m.group(1))
#             if is_valid_claim(cleaned):
#                 candidates.add(cleaned)

#         # Bullet point
#         m = re.match(r'^\s*[-*+]\s+(.+)$', line)
#         if m:
#             cleaned = clean_text(m.group(1))
#             if is_valid_claim(cleaned):
#                 candidates.add(cleaned)

#         # Bold text
#         for m in re.finditer(r'\*\*([^*\n]{8,150})\*\*', line):
#             cleaned = clean_text(m.group(1))
#             if is_valid_claim(cleaned):
#                 candidates.add(cleaned)

#         # Kalimat deskriptif (bukan link, bukan navigasi)
#         if (len(line) > 20 and len(line) < 200
#                 and not line.startswith('[')
#                 and not line.startswith('http')
#                 and not line.startswith('#')):
#             cleaned = clean_text(line)
#             if is_valid_claim(cleaned):
#                 candidates.add(cleaned)

#     # Paragraf pendek informatif
#     for para in re.split(r'\n{2,}', content):
#         para = para.strip()
#         if 20 < len(para) < 300 and not para.startswith('http'):
#             cleaned = clean_text(para)
#             if is_valid_claim(cleaned):
#                 candidates.add(cleaned)

#     return sorted(list(candidates))


# # ──────────────────────────────────────────
# # STEP 2: CLASSIFY CLAIMS
# # ──────────────────────────────────────────
# def classify_claim(claim: str) -> str:
#     claim_lower = claim.lower()
#     for kw in GENERAL_KEYWORDS:
#         if kw in claim_lower:
#             return "GENERAL"
#     return "SPECIFIC"


# # ──────────────────────────────────────────
# # STEP 3: LOAD REVIEWS
# # ──────────────────────────────────────────
# def load_all_reviews() -> dict:
#     all_reviews = defaultdict(list)
#     for ota in ["agoda", "booking"]:
#         for prop in PROPERTIES:
#             path = REVIEWS_DIR / ota / prop / "all_reviews.json"
#             if not path.exists():
#                 continue
#             try:
#                 data = json.loads(path.read_text(encoding='utf-8'))
#                 for r in data:
#                     text = r.get("text", "")
#                     if text:
#                         all_reviews[prop].append({
#                             "text": text,
#                             "source": ota,
#                             "rating": r.get("rating"),
#                         })
#             except Exception as e:
#                 print(f"  [WARN] Gagal load {path}: {e}")
#     return dict(all_reviews)


# # ──────────────────────────────────────────
# # STEP 4: SENTIMENT
# # ──────────────────────────────────────────
# def get_sentiment(text: str) -> str:
#     text_lower = text.lower()
#     pos = sum(1 for w in POSITIVE_WORDS if w in text_lower)
#     neg = sum(1 for w in NEGATIVE_WORDS if w in text_lower)
#     if pos > neg:
#         return "positive"
#     elif neg > pos:
#         return "negative"
#     return "neutral"


# # ──────────────────────────────────────────
# # STEP 5: VALIDATE CLAIM
# # ──────────────────────────────────────────
# def extract_keywords_from_claim(claim: str) -> list:
#     claim_lower = claim.lower()
#     keywords = []
#     for kw in SPECIFIC_KEYWORDS + GENERAL_KEYWORDS:
#         if kw in claim_lower:
#             keywords.append(kw)
#     if not keywords:
#         stop_words = {
#             'a','an','the','and','or','of','in','at','to','for',
#             'is','are','with','on','by','from','that','this',
#             'we','our','your','be','has','have','it','its',
#         }
#         words = [w for w in re.findall(r'\b\w{4,}\b', claim_lower)
#                  if w not in stop_words]
#         keywords = words[:5]
#     return keywords


# def find_evidence(reviews: list, keywords: list) -> str:
#     best = None
#     best_score = 0
#     for r in reviews:
#         text_lower = r["text"].lower()
#         score = sum(1 for kw in keywords if kw in text_lower)
#         if score > best_score:
#             best_score = score
#             best = r
#     if not best:
#         return "No review mentions this topic"
#     sentences = re.split(r'[.!?\n]', best["text"])
#     for s in sentences:
#         s = s.strip()
#         if len(s) > 20 and any(kw in s.lower() for kw in keywords):
#             s = re.sub(r'^(I |We |They |It )', '', s)
#             return s[:200].strip()
#     return best["text"][:150].strip()


# def validate_claim(claim: str, claim_type: str, reviews: list) -> dict:
#     keywords = extract_keywords_from_claim(claim)
#     positive_reviews, negative_reviews, neutral_reviews = [], [], []

#     for r in reviews:
#         text_lower = r["text"].lower()
#         if not any(kw in text_lower for kw in keywords):
#             continue
#         sentiment = get_sentiment(r["text"])
#         if sentiment == "positive":
#             positive_reviews.append(r)
#         elif sentiment == "negative":
#             negative_reviews.append(r)
#         else:
#             neutral_reviews.append(r)

#     pos   = len(positive_reviews)
#     neg   = len(negative_reviews)
#     neu   = len(neutral_reviews)
#     total = pos + neg + neu

#     if total == 0:
#         status   = f"UNCONFIRMED_{claim_type}"
#         evidence = "No review mentions this topic"
#     elif pos > neg:
#         status   = "VALID"
#         evidence = find_evidence(positive_reviews, keywords)
#     else:
#         status   = "DISPUTED"
#         evidence = find_evidence(negative_reviews, keywords)

#     return {
#         "status": status,
#         "positive_count": pos,
#         "negative_count": neg,
#         "neutral_count": neu,
#         "evidence": evidence,
#     }


# # ──────────────────────────────────────────
# # STEP 6 & 7: BUILD OUTPUT + REPORT
# # ──────────────────────────────────────────
# def build_claims_json(all_claims: dict) -> dict:
#     result = {}
#     for prop, claims in all_claims.items():
#         result[prop] = [
#             {"claim_number": i+1, "claim": c["claim"], "claim_type": c["claim_type"]}
#             for i, c in enumerate(claims)
#         ]
#     return result


# def build_validation_json(all_claims: dict, all_reviews: dict) -> list:
#     results = []
#     for prop, claims in all_claims.items():
#         reviews = all_reviews.get(prop, [])
#         print(f"  [{prop.upper()}] {len(claims)} klaim | {len(reviews)} reviews")
#         for i, c in enumerate(claims):
#             v = validate_claim(c["claim"], c["claim_type"], reviews)
#             results.append({
#                 "property":       prop,
#                 "claim_number":   i + 1,
#                 "claim":          c["claim"],
#                 "claim_type":     c["claim_type"],
#                 "status":         v["status"],
#                 "positive_count": v["positive_count"],
#                 "negative_count": v["negative_count"],
#                 "neutral_count":  v["neutral_count"],
#                 "evidence":       v["evidence"],
#             })
#     return results


# def compute_stats(validation: list, prop: str) -> dict:
#     rows = [r for r in validation if r["property"] == prop]
#     total       = len(rows)
#     valid       = sum(1 for r in rows if r["status"] == "VALID")
#     disputed    = sum(1 for r in rows if r["status"] == "DISPUTED")
#     unc_general = sum(1 for r in rows if r["status"] == "UNCONFIRMED_GENERAL")
#     unc_specific= sum(1 for r in rows if r["status"] == "UNCONFIRMED_SPECIFIC")
#     valid_rate  = (valid / total * 100) if total else 0
#     return {
#         "total": total, "valid": valid, "disputed": disputed,
#         "unc_general": unc_general, "unc_specific": unc_specific,
#         "valid_rate": valid_rate, "rows": rows,
#     }


# def generate_report(validation: list) -> str:
#     stats = {p: compute_stats(validation, p) for p in PROPERTIES}
#     s = stats["sabandari"]
#     top_valid    = [r for r in s["rows"] if r["status"] == "VALID"][:5]
#     disputed_list= [r for r in s["rows"] if r["status"] == "DISPUTED"]

#     lines = []
#     lines.append("# Hotel Claim Validation — Competitive Analysis Report\n")
#     lines.append("---\n")

#     # 1. Executive Summary
#     lines.append("## 1. Executive Summary\n")
#     total_all     = sum(st["total"]    for st in stats.values())
#     total_valid   = sum(st["valid"]    for st in stats.values())
#     total_disputed= sum(st["disputed"] for st in stats.values())
#     total_unc     = sum(st["unc_general"] + st["unc_specific"] for st in stats.values())
#     lines.append(f"- **Total claims analyzed:** {total_all}")
#     lines.append(f"- **VALID:** {total_valid} ({total_valid/total_all*100:.1f}%)")
#     lines.append(f"- **DISPUTED:** {total_disputed} ({total_disputed/total_all*100:.1f}%)")
#     lines.append(f"- **UNCONFIRMED:** {total_unc} ({total_unc/total_all*100:.1f}%)\n")
#     lines.append("> Analysis based on combined Agoda + Booking.com reviews\n")

#     # 2. Property Analysis
#     lines.append("---\n")
#     lines.append("## 2. Property Analysis\n")
#     lines.append("### 🏠 Sabandari *(Primary Property)*\n")
#     lines.append("| Metric | Value |")
#     lines.append("|--------|-------|")
#     lines.append(f"| Total Claims | {s['total']} |")
#     lines.append(f"| VALID | {s['valid']} ({s['valid_rate']:.1f}%) |")
#     lines.append(f"| DISPUTED | {s['disputed']} |")
#     lines.append(f"| UNCONFIRMED_GENERAL | {s['unc_general']} |")
#     lines.append(f"| UNCONFIRMED_SPECIFIC | {s['unc_specific']} |\n")

#     if top_valid:
#         lines.append("**Top VALID Claims:**\n")
#         for r in top_valid:
#             lines.append(f"- ✅ {r['claim']} *(+{r['positive_count']} pos, -{r['negative_count']} neg)*")
#         lines.append("")

#     if disputed_list:
#         lines.append("**DISPUTED Claims (Perlu Perhatian):**\n")
#         for r in disputed_list:
#             lines.append(f"- ❌ {r['claim']} → _{r['evidence'][:100]}_")
#         lines.append("")

#     lines.append("### 🏨 Competitors\n")
#     for prop in ["arya_villa", "bucu_view", "gayatri"]:
#         st   = stats[prop]
#         name = prop.replace("_", " ").title()
#         lines.append(f"**{name}:** {st['total']} claims | ✅ {st['valid']} VALID ({st['valid_rate']:.1f}%) | ❌ {st['disputed']} DISPUTED\n")

#     # 3. Competitive Analysis
#     lines.append("---\n")
#     lines.append("## 3. Competitive Analysis\n")
#     lines.append("| Property | Total | VALID | VALID Rate | DISPUTED | UNCONFIRMED |")
#     lines.append("|----------|-------|-------|------------|----------|-------------|")
#     sorted_props = sorted(PROPERTIES, key=lambda p: stats[p]["valid_rate"], reverse=True)
#     for prop in sorted_props:
#         st   = stats[prop]
#         name = prop.replace("_", " ").title()
#         mark = " ⭐" if prop == "sabandari" else ""
#         unc  = st["unc_general"] + st["unc_specific"]
#         lines.append(f"| {name}{mark} | {st['total']} | {st['valid']} | {st['valid_rate']:.1f}% | {st['disputed']} | {unc} |")
#     rank = sorted_props.index("sabandari") + 1
#     lines.append(f"\n> Sabandari berada di **posisi {rank}** dari 4 properti berdasarkan VALID rate.\n")

#     # 4. Key Insights
#     lines.append("---\n")
#     lines.append("## 4. Key Insights & Opportunities\n")
#     lines.append("### Strength Areas (Sabandari)\n")
#     for r in top_valid[:3]:
#         lines.append(f"- **{r['claim']}** — dikonfirmasi {r['positive_count']} review positif")
#     lines.append("")
#     lines.append("### Improvement Opportunities\n")
#     for prop in ["arya_villa", "bucu_view", "gayatri"]:
#         st       = stats[prop]
#         disputed = [r for r in st["rows"] if r["status"] == "DISPUTED"][:2]
#         if disputed:
#             name = prop.replace("_", " ").title()
#             lines.append(f"**{name}** memiliki kelemahan di:")
#             for r in disputed:
#                 lines.append(f"  - {r['claim']} → _{r['evidence'][:80]}_")
#     lines.append("")

#     # 5. Recommendations
#     lines.append("---\n")
#     lines.append("## 5. Recommendations\n")
#     lines.append("### Short Term (1–3 bulan)\n")
#     lines.append("- Perbaiki area DISPUTED segera (cek operasional langsung)")
#     lines.append("- Highlight top VALID claims di marketing material\n")
#     lines.append("### Medium Term (3–6 bulan)\n")
#     lines.append("- Investigasi UNCONFIRMED_SPECIFIC — validasi langsung ke properti")
#     lines.append("- Monitor review kompetitor yang DISPUTED sebagai peluang diferensiasi\n")
#     lines.append("### Long Term (6–12 bulan)\n")
#     lines.append("- Tingkatkan USP yang sudah VALID menjadi brand identity")
#     lines.append("- Kembangkan experience unik yang belum dimiliki kompetitor\n")
#     lines.append("---\n")
#     lines.append("*Report generated by final_master_pipeline.py*\n")

#     return "\n".join(lines)


# # ──────────────────────────────────────────
# # MAIN
# # ──────────────────────────────────────────
# def main():
#     print("=" * 55)
#     print("HOTEL CLAIM VALIDATION PIPELINE")
#     print("=" * 55)

#     print("\n[STEP 1] Extracting claims dari markdown...")
#     all_claims = {}
#     for prop in PROPERTIES:
#         raw_claims = extract_claims_from_markdown(WEBSITE_FILES[prop])
#         classified = [
#             {"claim": c, "claim_type": classify_claim(c)}
#             for c in raw_claims
#         ]
#         all_claims[prop] = classified
#         print(f"  {prop}: {len(classified)} claims")

#     print("\n[STEP 2] Loading reviews...")
#     all_reviews = load_all_reviews()
#     for prop in PROPERTIES:
#         rev     = all_reviews.get(prop, [])
#         sources = set(r["source"] for r in rev)
#         print(f"  {prop}: {len(rev)} reviews ({', '.join(sources)})")

#     print("\n[STEP 3] Saving claims.json...")
#     claims_output = build_claims_json(all_claims)
#     claims_path   = OUTPUT_DIR / "claims.json"
#     claims_path.write_text(json.dumps(claims_output, indent=2, ensure_ascii=False), encoding='utf-8')
#     total_claims  = sum(len(v) for v in claims_output.values())
#     print(f"  Saved: {claims_path} ({total_claims} total claims)")

#     print("\n[STEP 4] Validating claims vs reviews...")
#     validation = build_validation_json(all_claims, all_reviews)
#     val_path   = OUTPUT_DIR / "claim_validation.json"
#     val_path.write_text(json.dumps(validation, indent=2, ensure_ascii=False), encoding='utf-8')
#     print(f"  Saved: {val_path} ({len(validation)} entries)")

#     print("\n[STEP 5] Generating report.md...")
#     report_md   = generate_report(validation)
#     report_path = OUTPUT_DIR / "report.md"
#     report_path.write_text(report_md, encoding='utf-8')
#     print(f"  Saved: {report_path}")

#     print("\n" + "=" * 55)
#     print("SUMMARY")
#     print("=" * 55)
#     for prop in PROPERTIES:
#         rows     = [r for r in validation if r["property"] == prop]
#         total    = len(rows)
#         valid    = sum(1 for r in rows if r["status"] == "VALID")
#         disputed = sum(1 for r in rows if r["status"] == "DISPUTED")
#         unc_g    = sum(1 for r in rows if r["status"] == "UNCONFIRMED_GENERAL")
#         unc_s    = sum(1 for r in rows if r["status"] == "UNCONFIRMED_SPECIFIC")
#         rate     = valid / total * 100 if total else 0
#         print(f"\n  {prop.upper()}")
#         print(f"    Total : {total}")
#         print(f"    VALID : {valid} ({rate:.1f}%)")
#         print(f"    DISP  : {disputed}")
#         print(f"    UNC_G : {unc_g}")
#         print(f"    UNC_S : {unc_s}")

#     print(f"\n[DONE] Output:")
#     print(f"  → {claims_path}")
#     print(f"  → {val_path}")
#     print(f"  → {report_path}")


# if __name__ == "__main__":
#     main()


"""
final_master_pipeline.py
Hotel Claim Validation - Complete Pipeline

Output:
  data/processed/claims.json
  data/processed/claim_validation.json
  data/processed/report.md

Run:
  python final_master_pipeline.py
"""

import json, re, os
from pathlib import Path
from collections import defaultdict

# ──────────────────────────────────────────
# CONFIG
# ──────────────────────────────────────────
BASE_DIR     = Path(__file__).parent
WEBSITES_DIR = BASE_DIR / "data" / "raw" / "websites"
REVIEWS_DIR  = BASE_DIR / "data" / "raw" / "reviews"
OUTPUT_DIR   = BASE_DIR / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PROPERTIES = ["sabandari", "arya_villa", "bucu_view", "gayatri"]

WEBSITE_FILES = {
    "sabandari":  WEBSITES_DIR / "sabandari"  / "sabandari_full.md",
    "arya_villa": WEBSITES_DIR / "arya_villa" / "aryaVilla_full.md",
    "bucu_view":  WEBSITES_DIR / "bucu_view"  / "bucuviewresort_full.md",
    "gayatri":    WEBSITES_DIR / "gayatri"    / "gayatriubud_full.md",
}

# ──────────────────────────────────────────
# KEYWORD LISTS
# ──────────────────────────────────────────
GENERAL_KEYWORDS = [
    "air conditioned", "air conditioning", "air-conditioned",
    "wifi", "wi-fi", "wireless internet", "wireless internet",
    "hairdryer", "hair dryer", "hair-dryer",
    "television", "minibar", "mini bar", "mini-bar",
    "bathrobe", "bathrobes", "room safe", "safe deposit",
    "telephone", "telepon", "idd telephone",
    "towel", "handuk", "linen", "hot water",
    "shower", "toilet", "bathroom", "kamar mandi",
    "desk", "wardrobe", "ceiling fan",
    "laundry", "iron", "ironing board",
]

SPECIFIC_KEYWORDS = [
    "infinity pool", "rice field", "sawah", "rice paddy", "rice terrace",
    "rice paddies", "view", "pemandangan", "panorama",
    "spa", "massage", "pijat", "treatment", "wellness", "beauty salon",
    "yoga", "meditation", "meditasi", "cooking class", "cooking experience",
    "floating breakfast", "breakfast", "sarapan", "afternoon tea",
    "restaurant", "dining", "cafe", "snack", "cocktail", "wine",
    "shuttle", "transport", "transfer", "free shuttle", "airport transfer",
    "tour", "excursion", "activity", "cycling", "trekking",
    "balinese", "traditional", "culture", "ceremony", "temple",
    "garden", "taman", "jungle", "tropical",
    "location", "lokasi", "walking distance", "jalan kaki",
    "ubud center", "ubud market", "central ubud",
    "private pool", "private garden", "private balcony",
    "villa", "bungalow", "suite",
    "welcome drink", "fruit basket", "turndown",
    "pool", "kolam renang",
    "bicycle", "bike", "airport",
    "boutique", "architect", "design", "stone", "wooden",
    "service", "staff", "pelayanan", "personal service",
    "room service", "daily service",
    "balcony", "terrace", "teras",
]

POSITIVE_WORDS = [
    "great", "good", "excellent", "amazing", "wonderful", "fantastic",
    "beautiful", "perfect", "lovely", "superb", "outstanding", "exceptional",
    "awesome", "brilliant", "impressive", "stunning", "breathtaking",
    "clean", "comfortable", "cozy", "spacious", "nice", "pleasant",
    "friendly", "helpful", "attentive", "professional", "warm",
    "delicious", "tasty", "fresh", "generous", "copious",
    "highly recommend", "recommend", "loved", "enjoyed", "love",
    "fabulous", "terrific", "spectacular", "magnificent",
    "bagus", "bersih", "nyaman", "indah", "luar biasa", "sempurna",
    "enak", "memuaskan", "ramah", "terbaik", "senang", "menikmati",
    "worth", "value", "liked", "impressed", "satisfied",
]

NEGATIVE_WORDS = [
    "bad", "poor", "terrible", "horrible", "awful", "disappointing",
    "not working", "broken", "dirty", "slow", "noisy",
    "rude", "unfriendly", "unhelpful", "unprofessional",
    "overpriced", "expensive", "not worth", "waste",
    "not clean", "smelly", "moldy", "bugs", "insects",
    "cold food", "tiny", "cramped", "dark",
    "no hot water", "no wifi", "no ac",
    "rusak", "kotor", "lambat", "jelek", "buruk", "kecewa",
    "tidak bersih", "tidak nyaman", "sempit",
    "not recommend", "would not recommend", "avoid",
    "complaint", "issue", "problem", "unfortunately",
    "missing", "not available", "tidak ada", "kekurangan",
]

# ──────────────────────────────────────────
# HOSPITALITY KEYWORDS - klaim harus mengandung
# minimal 1 dari keyword ini supaya dianggap relevan
# ──────────────────────────────────────────
HOSPITALITY_KEYWORDS = [
    # fasilitas
    "pool", "kolam", "spa", "gym", "fitness", "yoga", "restaurant",
    "cafe", "bar", "breakfast", "sarapan", "lunch", "dinner", "makan",
    "wifi", "air condition", "shower", "bath", "toilet", "room", "kamar",
    "bed", "tempat tidur", "balcony", "teras", "garden", "taman",
    "view", "pemandangan", "rice", "sawah", "jungle", "hutan",
    # layanan
    "service", "staff", "shuttle", "transport", "transfer", "pickup",
    "tour", "excursion", "activity", "massage", "treatment", "laundry",
    "parking", "check-in", "checkout", "concierge",
    # lokasi
    "location", "lokasi", "ubud", "bali", "center", "market", "temple",
    "walking distance", "jalan kaki", "minute", "menit",
    # tipe properti
    "villa", "bungalow", "suite", "room", "kamar", "private", "boutique",
    # makanan/minuman
    "cocktail", "wine", "juice", "coffee", "kopi", "tea", "teh",
    "menu", "food", "drink", "beverage",
    # experience unik
    "cooking class", "balinese", "traditional", "ceremony", "culture",
    "afternoon tea", "welcome drink", "fruit basket", "sunset",
    "infinity", "rice field", "rice paddy",
]

# ──────────────────────────────────────────
# STEP 1: CLEAN & VALIDATE CLAIMS
# ──────────────────────────────────────────
def clean_text(text: str) -> str:
    """Bersihkan teks dari markdown artifacts, URL, HTML."""
    # Hapus image markdown: ![alt](url)
    text = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', text)
    # Hapus link markdown tapi simpan teksnya: [text](url) -> text
    text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)
    # Hapus link markdown yang tidak lengkap: [text]( atau [text](
    text = re.sub(r'\[[^\]]*\]\(', '', text)
    # Hapus URL
    text = re.sub(r'https?://\S+', '', text)
    # Hapus bold/italic
    text = re.sub(r'\*{1,3}([^*]+)\*{1,3}', r'\1', text)
    # Hapus heading marker
    text = re.sub(r'^#{1,6}\s*', '', text, flags=re.MULTILINE)
    # Hapus HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    # Hapus karakter markdown
    text = re.sub(r'[_~`|\\]', '', text)
    # Hapus data:image
    text = re.sub(r'data:image/\S+', '', text)
    # Hapus kurung yang tersisa
    text = re.sub(r'\(\s*\)', '', text)
    text = re.sub(r'\[\s*\]', '', text)
    # Bersihkan whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    # Hapus trailing punctuation yang tidak perlu
    text = text.strip('.,;:- ')
    return text


def is_latin_dominant(text: str) -> bool:
    """Pastikan teks didominasi huruf Latin, bukan China/Korea/Jepang/Arab."""
    latin_chars = len(re.findall(r'[a-zA-Z\s\d.,!?-]', text))
    total_chars = len(text)
    if total_chars == 0:
        return False
    return (latin_chars / total_chars) >= 0.7


def has_hospitality_context(text: str) -> bool:
    """Pastikan klaim mengandung konteks hospitality yang relevan."""
    text_lower = text.lower()
    return any(kw in text_lower for kw in HOSPITALITY_KEYWORDS)


def is_valid_claim(text: str) -> bool:
    """
    Filter ketat: hanya loloskan klaim yang benar-benar bermakna
    sebagai klaim properti hotel.
    """
    # Panjang minimal dan maksimal
    if len(text) < 10 or len(text) > 250:
        return False

    # Harus dominan huruf Latin
    if not is_latin_dominant(text):
        return False

    # Harus ada minimal 3 kata
    words = text.split()
    if len(words) < 3:
        return False

    # Harus mengandung konteks hospitality
    if not has_hospitality_context(text):
        return False

    text_lower = text.lower()

    # Daftar pattern yang harus dibuang
    SKIP_PATTERNS = [
        # Navigasi website
        r'skip to', r'go to top', r'page load', r'back to top',
        r'scroll down', r'read more', r'learn more', r'click here',
        r'view details', r'discover more', r'explore more',
        r'check availability', r'book now', r'reserve now',
        r'find out more', r'see more', r'show more',
        # Cookie & legal
        r'cookie', r'consent', r'privacy policy', r'gdpr',
        r'accept all', r'reject all', r'save my preferences',
        r'personal data', r'data processed', r'legal requirement',
        r'siteminder', r'independently processed',
        r'retain.*period', r'comply.*rule', r'government tax',
        r'service charge', r'tax.*included', r'included in the price',
        # Form & booking widget
        r'check.?in', r'check.?out', r'promo code',
        r'adults?\s*$', r'children\s*$', r'infants?\s*$',
        r'ages \d+', r'number of guest',
        # Review artifacts - teks yang berasal dari review tamu bukan website
        r'hotel response', r'helpful\s*$', r'not helpful',
        r'reviewed:', r'scored \d+', r'\d+ nights?\s*[·•]',
        r'continue reading', r'solo traveler', r'couple\s*$',
        r'regretted', r'recommend choosing', r'stayed here for',
        r'highly recommend', r'very good property', r'very cool hotel',
        r'"good afternoon', r'"spent \d+',
        # Link artifacts
        r'^\[', r'\]\($', r'!\[', r'\]\(',
        r'slide \d+', r'gallery\s*\[', r'pool \d+\s*$',
        r'garden \d+\s*$', r'living \d+\s*$', r'library \d+',
        # Tanggal blog dan artikel
        r'^\d{1,2}/\d{1,2}/\d{4}',
        r'^\d{4}-\d{2}-\d{2}',
        r'^\w+\s+\d{1,2},?\s+\d{4}$',
        r'culture & religion', r'art, culture', r'blog from bali',
        r'politics, tourism',
        # Arah jalan / petunjuk arah
        r'belok kiri', r'belok kanan', r'jalan raya',
        r'kira-kira \d+', r'meter ada', r'papan nama',
        r'ikuti terus jalan', r'dari ujung',
        # Teks tidak bermakna
        r'^\d+\s*(year|month|day|hour)',
        r'^\d+\+?\s*$',
        r'^[^a-zA-Z]+$',
        r'^\#', r'^## villa', r'^## bucu', r'^## arya', r'^## gayatri',
        r'google analytics', r'google tag', r'doubleclick',
        r'wordpress', r'elementor', r'cookieyes',
        r'never expires', r'session\s*$',
        r'powered by', r'all rights reserved',
        r'no cookies to display',
        # Nama properti saja tanpa konteks
        r'^villa sabandari$', r'^bucu view$',
        r'^arya villas?\s*ubud$', r'^gayatri$',
        r'^sabandari$', r'^arya villa$',
        r'^arya villas ubud$', r'^bucu view resort$',
        # Social media & misc
        r'follow us', r'share on', r'subscribe',
        r'instagram', r'facebook', r'twitter', r'youtube',
        r'whatsapp', r'tripadvisor',
        r'joined.*book', r'travel agent', r'industry partner',
        r'surabaya.*feb', r'klik n book',
        # Staff title standalone
        r'asst\.?\s*sales', r'sales manager', r'front desk',
        r'general manager\s*$', r'housekeeping\s*$',
        # Nomor telepon / HP
        r'nomor hp', r'nomor telepon', r'\+62', r'0821', r'0812',
        # Quote review yang masuk ke website
        r'^"[A-Z].*\.\s*"$',
        r'^"spent \d+', r'^"very good', r'^"good afternoon',
        r'^"discover why', r'^"enjoy peace',
        # Heading yang hanya nama properti
        r'^# ', r'^## villa sabandari', r'^## arya',
        # Tour itinerary dengan jam (bukan klaim fasilitas)
        r'^\d{1,2}:\d{2}\s*[–-]', r'^\d{1,2}:\d{2} –',
        # Teks video/subtitle settings
        r'font size', r'text edge style', r'font family', r'drop shadow',
        r'monospace', r'proportional', r'small caps',
        # Kalimat tidak lengkap / fragment
        r'^room facilities:?\s*$', r'^in your private bathroom$',
        r'^best room types', r'^information of your children',
        r'^socket near the bed', r'^inner courtyard view$',
        r'^thinking about joining', r'^held daily in our',
        r'^here, dining is', r'^history of ',
        r'^mission\s*:', r'^reviews aren.t verified',
        # Artikel blog / event
        r'nyepi day \d{4}', r'purnama:', r'rediscovering the symphony',
        r'awakening your senses', r'showcasing authentic',
        r'klik n book', r'joined.*book',
        # Jalan / alamat
        r'^jl\.', r'^jalan raya', r'kecamatan', r'kabupaten',
        r'singakerta', r'gianyar',
        # Marketing fluff tanpa informasi konkret
        r'^welcome to the crown jewel',
        r'^whether you.re seeking',
        r'^from the moment you step',
        r'^every moment is crafted',
        r'^at arya villas ubud, we invite',
        r'create cherished memories',
        r'create lasting memories',
        r'^choose from an array',
        r'^here.s what makes',
        r'^immerse yourselves in',
        # Teks dalam bahasa Jerman / Belanda / Prancis (non-English non-Indonesia)
        r'\baus eigener erfahrung\b', r'\baußerdem\b', r'\bist das\b',
        r'\bbali reisen\b', r'\bein paradies\b', r'\bideale urlaubsziel\b',
        r'\bkurzum\b', r'\bnicht einfach\b', r'\beiland van de goden\b',
        r'\bhet\b.*\bvan\b', r'\bubud bali\b.*\bnatuurlijk habitat\b',
        r'\bparijs\b', r'\bhôtel\b',
        # Fragment / kalimat tidak selesai
        r'^room facilities:?\s*$',
        r'^co\s*[–-]\s*working space$',
        r'^comfy beds,?\s+\d',
        r'^singel\s*/\s*double bed$',
        r'^retreat villa resto$',
        r'^gayatri retreat villa and resto$',
        r'^gayatri retreat villa & resto$',
        r'^arya villas ubud:',
        r'^welcome to arya villas',
        r'^boutique hotel in ubud',
        r'^boutique h.tel',
        r'^bali wedding ceremony$',
        r'^bali by the book$',
        # Artikel/event blog
        r'nyepi day \d{4}',
        r'^discover the spiritual essence of nyepi',
        r'^purnama:', r'^rediscovering',
        r'showcasing authentic balinese hospitality',
        # Klaim duplikat / variasi nama kamar tanpa info tambahan
        r'^baris is (an|the) upstairs room',
        r'^barong is (an|the) upstairs room',
        r'^kecak is', r'^legong is', r'^lenso is', r'^telek is',
        # Promosi diskon
        r'enjoy \d+% off', r'limited-time offer',
        r'discounted price', r'visit us today',
        # Kalimat lingkungan/green yang tidak relevan
        r'kitchen waste.*taken home', r'leftovers.*feed the pigs',
        r'green.*operation.*hotel', r'responsibility.*guesthouse',
        # Teks non-English (German, Dutch, French) - cukup agresif
        r'\bwillkommen\b', r'\bgeniet van\b', r'\bontbijt\b',
        r'\bbiedt een\b', r'\bwanneer\b', r'\bkleins?chalig\b',
        r'\bein geschmackvolles\b', r'\bfür diese\b', r'\bihr nächster\b',
        r'\bdank unseren\b', r'\bder gute ruf\b', r'\bdieses boutique\b',
        r'\bso ist die\b', r'\baußerdem ist\b', r'\baus eigener\b',
        r'\bwelkom in\b', r'\bde barong\b', r'\bgeniet\b',
        r'\bhôtel\b', r'\bà ubud\b',
        # Alamat fisik
        r'^jalan pura', r'peliatan, ubud', r'gg\. cendana',
        r'singakerta, kecamatan', r'kabupaten gianyar',
        r'^jl\.?\s+raya', r'google my maps', r'google earth',
        r'view.*larger map', r'view larger image',
        r'view map in google', r'villa sabandari.*google',
        r'villa sabandari drone footage',
        r'open full screen', r'view larger',
        # Harga
        r'idr\d', r'price.*idr', r'idr.*approx', r'us\$\d',
        r'^the price is in rupiah',
        # Petunjuk praktis bukan klaim fasilitas
        r'print out the text below', r'show it to taxi',
        r'do not speak english', r'finding our location',
        r'please inform the staff.*evening',
        r'guests need to protect themselves from the sun',
        r'helmets are not obligatory',
        r'sarong', r'tirta empul tempel.*only.*sarong',
        r'pictures taken by.*staff',
        r'presentation of villa sabandari',
        r'what to expect in villa sabandari',
        r'your stay in villa sabandari',
        r'villa sabandari.*ubud.*bali$',
        r'villa sabandari – boutique hotel',
        r'villa sabandari – ein',
        r'klein?schalig hotel in ubud',
        r'small boutique hotel in ubud',
        r'boutique hotel in ubud \(bali\)',
        r"ubud's mastery in art",
        r'majorelle blue in ubud',
        r"'secret bali'",
        r'how the village of ubud came',
        r'open pavilion.*living room$',
        r'library.*music room$',
        r'other spaces in villa',
        r'location of the hotel',
        r'use of a tourist guide',
        r'via jln monkey forest',
        r'from \d{1,2}:\d{2}.*via.*back to villa',
        r'until \d{1,2}:\d{2}.*visit to the temple',
        r'guests are picked up at \d',
        r'drivers have bottled water',
        r'guests who book.*7 nights or more',
        r'voucher.*used for maximum \d+ consecutive hours',
        r'maximum 6 consecutive hours',
        r'through our cooperation with ecobali',
        r'paper and the plastic waste',
        r'sustainability.*villa',
        r'villa sabandari biedt',
        r'"weg van de drukte',
        r'"for the past 15 years',
        r'all those that offer bali accommodation',
        r'5 star bali resort.*guesthouse',
        r'supplement for a third guest',
        r'standard occupation is 2 guests',
        r'room rates per night depend',
        r'secure booking page for details',
        r'have a look at a short video',
        r'description can be downloaded as a pdf',
        r'sample tours.*pdf',
        r'information box in the room',
        r'best dinner spots in ubud',
        r'villa sabandari.*location on a larger',
        r'taxi company based in ubud',
        r'campuhan ridge walk',
        r'mid bali tour.*east bali tour',
        r'statue in the private garden',
        r'^it will feel good to return',
        r'^it is a deluxe room with a king',
        r'^room rates per night',
        r'that is how villa sabandari was born',
        r"villa sabandari's spa also offers",
        r'non-guests are most welcome',
        r'we work in close cooperation',
        r'single-room ac for guest accommodation',
        r'^room facilities:',
        r'^co\s*[–-]\s*working space',
        r'^comfy beds,?\s+\d',
        r'^terrace\s*-\s*garden view',
        r'^balcony\s*-\s*(garden|terrace)',
        r'^patio\s*-\s*private bathroom',
        r'^bathtub or shower$',
        r'inner courtyard view$',
        r'^retreat villa resto$',
        r'^superior king room room size',
        r'^stay inspired with truly balinese culture$',
        r'^enjoy \d+% off',
        r'discounted price.*visit us today',
        r'^arya villas ubud:',
        r'^welcome to arya villas ubud$',
        r'^escape to a 360-degree',
        r'^experience the ultimate in relaxation',
        r'^join us at wayang restaurant and immerse',
        r'every bite tells a story',
        r'^easy ubud market ride:',
        r'^embark on a culinary journey',
        r'^classic joglo villa\s*$',
        r'^singel\s*/\s*double bed$',
        r'^garden view wooden suite$',
        r'^paddy view wooden suite$',
        r'what we actually do to run villa sabandari',
        r'^discover the spiritual essence',
        r'^"discover why our guests love',
    ]

    for pattern in SKIP_PATTERNS:
        if re.search(pattern, text_lower):
            return False

    return True


def extract_claims_from_markdown(filepath: Path) -> list:
    """
    Extract klaim bermakna dari markdown file website hotel.
    Hanya ambil teks yang merupakan klaim fasilitas/layanan/experience nyata.
    """
    content = filepath.read_text(encoding='utf-8', errors='ignore')
    candidates = set()

    # Hapus seluruh blok cookie policy di awal (biasanya sebelum konten utama)
    # Tandanya adalah teks panjang berisi "cookie" sebelum heading utama
    content = re.sub(
        r'(We value your privacy.*?)(#{1,3}\s+(?:About|Welcome|Our|The|Where|Discover))',
        r'\2',
        content,
        flags=re.DOTALL | re.IGNORECASE
    )

    lines = content.split('\n')

    for line in lines:
        raw = line.strip()
        if not raw:
            continue

        # Skip baris yang jelas navigasi/link/gambar
        if raw.startswith('!['):
            continue
        if raw.startswith('"') and raw.endswith('"') and len(raw) > 80:
            # Quote review tamu yang masuk ke website - skip
            continue
        if re.match(r'^\[.*\]\(.*\)$', raw):
            continue
        if re.match(r'^-\s*\[.*\]\(', raw):
            continue
        # Skip baris tanggal blog: 10/06/2014, 22/03/2016, dll
        if re.match(r'^\d{1,2}/\d{2}/\d{4}', raw):
            continue
        # Skip baris arah jalan (Indonesia)
        if re.search(r'belok|kira-kira \d+|meter ada|papan nama|ikuti terus', raw.lower()):
            continue

        # --- Heading level 3-4 saja (### dan ####) ---
        # Heading ## biasanya nama properti atau section besar, skip
        m = re.match(r'^#{3,4}\s+(.+)$', raw)
        if m:
            cleaned = clean_text(m.group(1))
            if is_valid_claim(cleaned):
                candidates.add(cleaned)
            continue

        # --- Bullet point: - Air conditioned, - Free WiFi, dll ---
        m = re.match(r'^\s*[-*+]\s+(.+)$', raw)
        if m:
            inner = m.group(1).strip()
            # Skip kalau inner adalah link atau gambar
            if inner.startswith('[') or inner.startswith('!'):
                continue
            # Skip kalau inner adalah tanggal
            if re.match(r'^\d{1,2}/\d{2}/\d{4}', inner):
                continue
            cleaned = clean_text(inner)
            if is_valid_claim(cleaned):
                candidates.add(cleaned)
            continue

        # --- Kalimat deskriptif (bukan link, bukan heading, bukan quote) ---
        if (not raw.startswith('[')
                and not raw.startswith('!')
                and not raw.startswith('#')
                and not raw.startswith('>')
                and not raw.startswith('"')
                and not raw.startswith('http')
                and len(raw) > 20
                and len(raw) < 250):
            cleaned = clean_text(raw)
            if is_valid_claim(cleaned):
                candidates.add(cleaned)

    # --- Paragraf multi-line yang informatif ---
    for para in re.split(r'\n{2,}', content):
        para = para.strip()
        if (30 < len(para) < 300
                and not para.startswith('http')
                and not para.startswith('[')
                and not para.startswith('!')
                and not para.startswith('>')
                and not para.startswith('"')):
            cleaned = clean_text(para)
            if len(cleaned) <= 200 and is_valid_claim(cleaned):
                candidates.add(cleaned)

    return sorted(list(candidates))


# ──────────────────────────────────────────
# STEP 2: CLASSIFY CLAIMS
# ──────────────────────────────────────────
def classify_claim(claim: str) -> str:
    """Klasifikasi klaim: GENERAL (fasilitas standar) atau SPECIFIC (USP unik)."""
    claim_lower = claim.lower()
    for kw in GENERAL_KEYWORDS:
        if kw in claim_lower:
            return "GENERAL"
    return "SPECIFIC"


# ──────────────────────────────────────────
# STEP 3: LOAD REVIEWS
# ──────────────────────────────────────────
def load_all_reviews() -> dict:
    """Load dan gabung semua review dari Agoda + Booking per property."""
    all_reviews = defaultdict(list)
    for ota in ["agoda", "booking"]:
        for prop in PROPERTIES:
            path = REVIEWS_DIR / ota / prop / "all_reviews.json"
            if not path.exists():
                continue
            try:
                data = json.loads(path.read_text(encoding='utf-8'))
                for r in data:
                    text = r.get("text", "")
                    if text and len(text.strip()) > 10:
                        all_reviews[prop].append({
                            "text":   text,
                            "source": ota,
                            "rating": r.get("rating"),
                        })
            except Exception as e:
                print(f"  [WARN] Gagal load {path}: {e}")
    return dict(all_reviews)


# ──────────────────────────────────────────
# STEP 4: SENTIMENT ANALYSIS
# ──────────────────────────────────────────
def get_sentiment(text: str) -> str:
    """Return 'positive', 'negative', atau 'neutral'."""
    text_lower = text.lower()
    pos = sum(1 for w in POSITIVE_WORDS if w in text_lower)
    neg = sum(1 for w in NEGATIVE_WORDS if w in text_lower)
    if pos > neg:
        return "positive"
    elif neg > pos:
        return "negative"
    return "neutral"


# ──────────────────────────────────────────
# STEP 5: VALIDATE CLAIM VS REVIEWS
# ──────────────────────────────────────────
def extract_keywords_from_claim(claim: str) -> list:
    """Ambil keyword penting dari teks klaim."""
    claim_lower = claim.lower()
    keywords = []
    for kw in SPECIFIC_KEYWORDS + GENERAL_KEYWORDS:
        if kw in claim_lower:
            keywords.append(kw)
    if not keywords:
        stop_words = {
            'a','an','the','and','or','of','in','at','to','for',
            'is','are','with','on','by','from','that','this',
            'we','our','your','be','has','have','it','its','was',
        }
        words = [w for w in re.findall(r'\b\w{4,}\b', claim_lower)
                 if w not in stop_words]
        keywords = words[:5]
    return keywords


def find_evidence(reviews: list, keywords: list) -> str:
    """Cari kalimat paling relevan dari review sebagai evidence (paraphrase)."""
    best       = None
    best_score = 0
    for r in reviews:
        text_lower = r["text"].lower()
        score = sum(1 for kw in keywords if kw in text_lower)
        if score > best_score:
            best_score = score
            best = r
    if not best:
        return "No review mentions this topic"
    sentences = re.split(r'[.!?\n]', best["text"])
    for s in sentences:
        s = s.strip()
        if len(s) > 20 and any(kw in s.lower() for kw in keywords):
            s = re.sub(r'^(I |We |They |It )', '', s)
            return s[:200].strip()
    return best["text"][:150].strip()


def validate_claim(claim: str, claim_type: str, reviews: list) -> dict:
    """
    Validate 1 klaim terhadap semua review property.
    Gunakan majority vote: positif > negatif = VALID.
    """
    keywords         = extract_keywords_from_claim(claim)
    positive_reviews = []
    negative_reviews = []
    neutral_reviews  = []

    for r in reviews:
        text_lower = r["text"].lower()
        if not any(kw in text_lower for kw in keywords):
            continue
        sentiment = get_sentiment(r["text"])
        if sentiment == "positive":
            positive_reviews.append(r)
        elif sentiment == "negative":
            negative_reviews.append(r)
        else:
            neutral_reviews.append(r)

    pos   = len(positive_reviews)
    neg   = len(negative_reviews)
    neu   = len(neutral_reviews)
    total = pos + neg + neu

    if total == 0:
        status   = f"UNCONFIRMED_{claim_type}"
        evidence = "No review mentions this topic"
    elif pos > neg:
        status   = "VALID"
        evidence = find_evidence(positive_reviews, keywords)
    else:
        status   = "DISPUTED"
        evidence = find_evidence(negative_reviews, keywords)

    return {
        "status":        status,
        "positive_count": pos,
        "negative_count": neg,
        "neutral_count":  neu,
        "evidence":       evidence,
    }


# ──────────────────────────────────────────
# STEP 6: BUILD claims.json
# ──────────────────────────────────────────
def build_claims_json(all_claims: dict) -> dict:
    result = {}
    for prop, claims in all_claims.items():
        result[prop] = [
            {
                "claim_number": i + 1,
                "claim":        c["claim"],
                "claim_type":   c["claim_type"],
            }
            for i, c in enumerate(claims)
        ]
    return result


# ──────────────────────────────────────────
# STEP 7: BUILD claim_validation.json
# ──────────────────────────────────────────
def build_validation_json(all_claims: dict, all_reviews: dict) -> list:
    results = []
    for prop, claims in all_claims.items():
        reviews = all_reviews.get(prop, [])
        print(f"  [{prop.upper()}] {len(claims)} claims | {len(reviews)} reviews")
        for i, c in enumerate(claims):
            v = validate_claim(c["claim"], c["claim_type"], reviews)
            results.append({
                "property":       prop,
                "claim_number":   i + 1,
                "claim":          c["claim"],
                "claim_type":     c["claim_type"],
                "status":         v["status"],
                "positive_count": v["positive_count"],
                "negative_count": v["negative_count"],
                "neutral_count":  v["neutral_count"],
                "evidence":       v["evidence"],
            })
    return results


# ──────────────────────────────────────────
# STEP 8: GENERATE report.md
# ──────────────────────────────────────────
def compute_stats(validation: list, prop: str) -> dict:
    rows        = [r for r in validation if r["property"] == prop]
    total       = len(rows)
    valid       = sum(1 for r in rows if r["status"] == "VALID")
    disputed    = sum(1 for r in rows if r["status"] == "DISPUTED")
    unc_general = sum(1 for r in rows if r["status"] == "UNCONFIRMED_GENERAL")
    unc_specific= sum(1 for r in rows if r["status"] == "UNCONFIRMED_SPECIFIC")
    valid_rate  = (valid / total * 100) if total else 0
    return {
        "total": total, "valid": valid, "disputed": disputed,
        "unc_general": unc_general, "unc_specific": unc_specific,
        "valid_rate": valid_rate, "rows": rows,
    }


def generate_report(validation: list) -> str:
    stats        = {p: compute_stats(validation, p) for p in PROPERTIES}
    s            = stats["sabandari"]
    top_valid    = [r for r in s["rows"] if r["status"] == "VALID"][:5]
    disputed_list= [r for r in s["rows"] if r["status"] == "DISPUTED"]

    lines = []
    lines.append("# Hotel Claim Validation - Competitive Analysis Report")
    lines.append("")
    lines.append("---")
    lines.append("")

    # 1. Executive Summary
    lines.append("## 1. Executive Summary")
    lines.append("")
    total_all      = sum(st["total"]    for st in stats.values())
    total_valid    = sum(st["valid"]    for st in stats.values())
    total_disputed = sum(st["disputed"] for st in stats.values())
    total_unc      = sum(st["unc_general"] + st["unc_specific"] for st in stats.values())
    lines.append(f"- Total claims analyzed: {total_all}")
    lines.append(f"- VALID: {total_valid} ({total_valid/total_all*100:.1f}%)")
    lines.append(f"- DISPUTED: {total_disputed} ({total_disputed/total_all*100:.1f}%)")
    lines.append(f"- UNCONFIRMED: {total_unc} ({total_unc/total_all*100:.1f}%)")
    lines.append("")
    lines.append("Analysis based on combined Agoda and Booking.com reviews.")
    lines.append("")
    lines.append("---")
    lines.append("")

    # 2. Property Analysis
    lines.append("## 2. Property Analysis")
    lines.append("")
    lines.append("### Sabandari (Primary Property)")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|--------|-------|")
    lines.append(f"| Total Claims | {s['total']} |")
    lines.append(f"| VALID | {s['valid']} ({s['valid_rate']:.1f}%) |")
    lines.append(f"| DISPUTED | {s['disputed']} |")
    lines.append(f"| UNCONFIRMED_GENERAL | {s['unc_general']} |")
    lines.append(f"| UNCONFIRMED_SPECIFIC | {s['unc_specific']} |")
    lines.append("")

    if top_valid:
        lines.append("Top VALID Claims:")
        lines.append("")
        for r in top_valid:
            lines.append(f"- {r['claim']} (+{r['positive_count']} pos, -{r['negative_count']} neg)")
        lines.append("")

    if disputed_list:
        lines.append("DISPUTED Claims (perlu perhatian):")
        lines.append("")
        for r in disputed_list:
            lines.append(f"- {r['claim']}")
            lines.append(f"  Evidence: {r['evidence'][:120]}")
        lines.append("")

    lines.append("### Competitors")
    lines.append("")
    for prop in ["arya_villa", "bucu_view", "gayatri"]:
        st   = stats[prop]
        name = prop.replace("_", " ").title()
        lines.append(f"**{name}**")
        lines.append("")
        lines.append(f"- Total Claims: {st['total']}")
        lines.append(f"- VALID: {st['valid']} ({st['valid_rate']:.1f}%)")
        lines.append(f"- DISPUTED: {st['disputed']}")
        lines.append(f"- UNCONFIRMED_GENERAL: {st['unc_general']}")
        lines.append(f"- UNCONFIRMED_SPECIFIC: {st['unc_specific']}")
        lines.append("")

    lines.append("---")
    lines.append("")

    # 3. Competitive Analysis
    lines.append("## 3. Competitive Analysis")
    lines.append("")
    lines.append("| Property | Total | VALID | VALID Rate | DISPUTED | UNCONFIRMED |")
    lines.append("|----------|-------|-------|------------|----------|-------------|")
    sorted_props = sorted(PROPERTIES, key=lambda p: stats[p]["valid_rate"], reverse=True)
    for prop in sorted_props:
        st   = stats[prop]
        name = prop.replace("_", " ").title()
        mark = " (primary)" if prop == "sabandari" else ""
        unc  = st["unc_general"] + st["unc_specific"]
        lines.append(f"| {name}{mark} | {st['total']} | {st['valid']} | {st['valid_rate']:.1f}% | {st['disputed']} | {unc} |")
    rank = sorted_props.index("sabandari") + 1
    lines.append("")
    lines.append(f"Sabandari berada di posisi {rank} dari 4 properti berdasarkan VALID rate.")
    lines.append("")
    lines.append("---")
    lines.append("")

    # 4. Key Insights
    lines.append("## 4. Key Insights and Opportunities")
    lines.append("")
    lines.append("### Strength Areas - Sabandari")
    lines.append("")
    for r in top_valid[:3]:
        lines.append(f"- {r['claim']}")
        lines.append(f"  Confirmed by {r['positive_count']} positive reviews.")
    lines.append("")

    lines.append("### Competitor Weaknesses (Opportunities for Sabandari)")
    lines.append("")
    found_any = False
    for prop in ["arya_villa", "bucu_view", "gayatri"]:
        st       = stats[prop]
        dis_rows = [r for r in st["rows"] if r["status"] == "DISPUTED"][:3]
        if dis_rows:
            found_any = True
            name = prop.replace("_", " ").title()
            lines.append(f"**{name}** has weaknesses in:")
            lines.append("")
            for r in dis_rows:
                lines.append(f"- {r['claim']}")
                lines.append(f"  Evidence: {r['evidence'][:100]}")
            lines.append("")
    if not found_any:
        lines.append("No significant DISPUTED claims found in competitors.")
        lines.append("")

    lines.append("### UNCONFIRMED_SPECIFIC - Items to Investigate")
    lines.append("")
    lines.append("These claims appear on the website but are not mentioned in any guest review.")
    lines.append("Verify these are actually available and consider promoting them more actively.")
    lines.append("")
    unc_specific_rows = [r for r in s["rows"] if r["status"] == "UNCONFIRMED_SPECIFIC"][:5]
    for r in unc_specific_rows:
        lines.append(f"- {r['claim']}")
    lines.append("")
    lines.append("---")
    lines.append("")

    # 5. Recommendations
    lines.append("## 5. Recommendations")
    lines.append("")
    lines.append("### Short Term (1-3 months)")
    lines.append("")
    lines.append("- Address any DISPUTED claims immediately through operational improvements.")
    lines.append("- Highlight top VALID claims in all marketing materials and OTA listings.")
    lines.append("")
    lines.append("### Medium Term (3-6 months)")
    lines.append("")
    lines.append("- Investigate UNCONFIRMED_SPECIFIC claims - verify availability on-site.")
    lines.append("- Monitor competitor DISPUTED areas and position Sabandari as the stronger alternative.")
    lines.append("")
    lines.append("### Long Term (6-12 months)")
    lines.append("")
    lines.append("- Build brand identity around the strongest VALID claims.")
    lines.append("- Develop unique experiences that competitors do not offer.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("Report generated by final_master_pipeline.py")
    lines.append("")

    return "\n".join(lines)


# ──────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────
def main():
    print("=" * 55)
    print("HOTEL CLAIM VALIDATION PIPELINE")
    print("=" * 55)

    # Step 1: Extract claims
    print("\n[STEP 1] Extracting claims from markdown files...")
    all_claims = {}
    for prop in PROPERTIES:
        raw_claims = extract_claims_from_markdown(WEBSITE_FILES[prop])
        classified = [
            {"claim": c, "claim_type": classify_claim(c)}
            for c in raw_claims
        ]
        all_claims[prop] = classified
        general  = sum(1 for c in classified if c["claim_type"] == "GENERAL")
        specific = sum(1 for c in classified if c["claim_type"] == "SPECIFIC")
        print(f"  {prop}: {len(classified)} claims ({specific} SPECIFIC, {general} GENERAL)")

    # Step 2: Load reviews
    print("\n[STEP 2] Loading reviews...")
    all_reviews = load_all_reviews()
    for prop in PROPERTIES:
        rev     = all_reviews.get(prop, [])
        sources = set(r["source"] for r in rev)
        print(f"  {prop}: {len(rev)} reviews ({', '.join(sorted(sources))})")

    # Step 3: Save claims.json
    print("\n[STEP 3] Saving claims.json...")
    claims_output = build_claims_json(all_claims)
    claims_path   = OUTPUT_DIR / "claims.json"
    claims_path.write_text(
        json.dumps(claims_output, indent=2, ensure_ascii=False),
        encoding='utf-8'
    )
    total_claims = sum(len(v) for v in claims_output.values())
    print(f"  Saved: {claims_path} ({total_claims} total claims)")

    # Step 4: Validate claims
    print("\n[STEP 4] Validating claims vs reviews...")
    validation = build_validation_json(all_claims, all_reviews)
    val_path   = OUTPUT_DIR / "claim_validation.json"
    val_path.write_text(
        json.dumps(validation, indent=2, ensure_ascii=False),
        encoding='utf-8'
    )
    print(f"  Saved: {val_path} ({len(validation)} entries)")

    # Step 5: Generate report
    print("\n[STEP 5] Generating report.md...")
    report_md   = generate_report(validation)
    report_path = OUTPUT_DIR / "report.md"
    report_path.write_text(report_md, encoding='utf-8')
    print(f"  Saved: {report_path}")

    # Summary
    print("\n" + "=" * 55)
    print("SUMMARY")
    print("=" * 55)
    for prop in PROPERTIES:
        rows     = [r for r in validation if r["property"] == prop]
        total    = len(rows)
        valid    = sum(1 for r in rows if r["status"] == "VALID")
        disputed = sum(1 for r in rows if r["status"] == "DISPUTED")
        unc_g    = sum(1 for r in rows if r["status"] == "UNCONFIRMED_GENERAL")
        unc_s    = sum(1 for r in rows if r["status"] == "UNCONFIRMED_SPECIFIC")
        rate     = valid / total * 100 if total else 0
        print(f"\n  {prop.upper()}")
        print(f"    Total            : {total}")
        print(f"    VALID            : {valid} ({rate:.1f}%)")
        print(f"    DISPUTED         : {disputed}")
        print(f"    UNCONFIRMED_GEN  : {unc_g}")
        print(f"    UNCONFIRMED_SPEC : {unc_s}")

    print(f"\n[DONE] Output files:")
    print(f"  -> {claims_path}")
    print(f"  -> {val_path}")
    print(f"  -> {report_path}")


if __name__ == "__main__":
    main()