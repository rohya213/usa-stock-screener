import json
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests
# add pagination

# API ENDPOINTS
BASE_URL = "https://api.usaspending.gov/api/v2"
AWARD_ENDPOINT = f"{BASE_URL}/search/spending_by_award/"
TRANSACTION_ENDPOINT = f"{BASE_URL}/search/spending_by_transaction/"

# 30 day date range for recently recorded new awards
today = date.today()
start_date = today - timedelta(days=30)

# Filters for award_payload
award_filters = {
    "award_type_codes": ["A", "B", "C", "D"],
    "time_period": [
        {
            "start_date": start_date.isoformat(),
            "end_date": today.isoformat(),
            "date_type": "new_awards_only"
        }
    ]
}

# --------------------------------------------------
# 1a. Retrieve award-level data
# --------------------------------------------------

award_payload = {
    "filters": award_filters,
    "fields": [
        "Award ID", #
        "Recipient Name",#
        "Base Obligation Date",
        "Start Date",
        "End Date",
        "Award Amount",
        "Total Outlays", # total amount actually awarded based on the obligation transactions (federal action obli)
        "Awarding Agency",#
        "Awarding Sub Agency",#
        "Contract Award Type",
        "NAICS",#
        "PSC",#
        "Description"
    ],
    "limit": 100,
    "page": 1,
    "sort": "Base Obligation Date",
    "order": "desc"
}

award_response = requests.post(
    AWARD_ENDPOINT,
    json=award_payload,
    timeout=60
)
award_response.raise_for_status()

awards = award_response.json().get("results", [])
print(f"Award records retrieved: {len(awards)}")

# --------------------------------------------------
# 1b. Retrieve transaction-level data
# --------------------------------------------------

# Extract unique, non-empty Award IDs and wrap in double quotes for exact matching
award_ids = [
    f'"{row["Award ID"]}"'
    for row in awards
    if row.get("Award ID")
]
award_ids = list(dict.fromkeys(award_ids))  # deduplicate while preserving order

transactions = []
if award_ids:
    transaction_filters = {
        "award_type_codes": ["A", "B", "C", "D"],
        # A (BPA Call), C (Delivery Order) >> always tied to an existing parent agreement/IDV (mod_0 = parent IDV award)
        # B (Purchase Order), D (Definitive Contract) >> standalone awards (mod_0 = original contract award)
        "award_ids": award_ids
    }

transaction_payload = {
    "filters": transaction_filters,
    "fields": [
        "Award ID", # same as the award-level data
        "Recipient Name",
        "generated_internal_id", # unique identifier for the transaction
        "Recipient UEI", # unique entity identifier for the recipient
        "Action Date", # date of modification 
        "Action Type", # type of modification (used to identify which transaction is from the original award and also used to identify unexpected ceiling increases for subsequent mods)
        "Transaction Amount", # value of each transaction (federal action obligation)
        "Mod", # modification number of the transaction made on the award (0 = intial base award, usually has the sharpest immediate price rxn)
        "Transaction Description", # understand the nature of the trans
        "Award Type", # type of award (contract, grant, loan, etc.)
    ],
    "limit": 100,
    "page": 1,
    "sort": "Action Date",
    "order": "desc"
}

transaction_response = requests.post(
    TRANSACTION_ENDPOINT,
    json=transaction_payload,
    timeout=60
)
transaction_response.raise_for_status()
transactions = transaction_response.json().get("results", [])

print(f"Transaction records retrieved: {len(transactions)}")


# make steps 1 and 2 cleaner

# --------------------------------------------------
# 2. Save raw API as JSON and CSV files
# --------------------------------------------------

output_dir = Path("data/raw")
output_dir.mkdir(parents=True, exist_ok=True)

with open(output_dir / "awards_raw.json","w",encoding="utf-8") as file:
    json.dump(awards, file, indent=2, ensure_ascii=False)

with open(output_dir / "transactions_raw.json","w",encoding="utf-8") as file:
    json.dump(transactions, file, indent=2, ensure_ascii=False)

# Convert to DataFrames & clean numeric columns
awards_df = pd.DataFrame(awards)
for col in ["Award Amount", "Total Outlays"]:
    if col in awards_df.columns:
        awards_df[col] = pd.to_numeric(awards_df[col], errors="coerce")

transactions_df = pd.DataFrame(transactions)
if "Transaction Amount" in transactions_df.columns:
    transactions_df["Transaction Amount"] = pd.to_numeric(
        transactions_df["Transaction Amount"],
        errors="coerce"
    )

# Save CSV files
awards_df.to_csv(output_dir / "awards_raw.csv",index=False)
transactions_df.to_csv(output_dir / "transactions_raw.csv",index=False)

