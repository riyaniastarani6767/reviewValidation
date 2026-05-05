# Hotel Claim Validation — Review Analysis

## Cara Run
```bash
python final_master_pipeline.py
```

## Output
- `data/processed/claims.json` — 1522 claims dari 4 properti
- `data/processed/claim_validation.json` — validasi lengkap per claim
- `data/processed/report.md` — competitive analysis report

## Struktur Data
```
data/
├── raw/
│   ├── websites/     # Markdown dari website hotel
│   └── reviews/      # Review dari Agoda + Booking.com
└── processed/        # Output pipeline
```

## Status Definitions
- VALID: positive_count > negative_count
- DISPUTED: negative_count >= positive_count
- UNCONFIRMED_GENERAL: tidak ada review, fasilitas standar (AC, WiFi, dll)
- UNCONFIRMED_SPECIFIC: tidak ada review, fitur unik (yoga, infinity pool, dll)
