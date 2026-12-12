import json
from datetime import date, timedelta
from pathlib import Path
import pandas as pd
import requests

# API ENDPOINTS
BASE_URL = "https://api.usaspending.gov/api/v2"
TRANSACTION_ENDPOINT = f"{BASE_URL}/search/spending_by_transaction/"

today = date.today()
start_date = today - timedelta(days=30)

output_dir = Path(__file__).resolve().parent.parent / "data" / "raw"
output_dir.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 1. TRANSACTION FILTERS AND PAYLOAD
# --------------------------------------------------

transaction_filters = {
    "award_type_codes": ["A", "B", "C", "D"],
    "time_period": [
        {
            "start_date": start_date.isoformat(),
            "end_date": today.isoformat(),
        }
    ]
}

transaction_payload = {
    "filters": transaction_filters,
    "fields": [
        # "Award ID", # same as the award-level data
        "Recipient Name",
        "Recipient UEI", # unique entity identifier for the recipient
        # "generated_internal_id", # unique identifier for the award (not an individual transaction id)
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

# --------------------------------------------------
# 2. RETRIEVE ALL TRANSACTION RECORDS
# --------------------------------------------------

response = requests.post(
    TRANSACTION_ENDPOINT,
    json=transaction_payload,
    timeout=60
)
response.raise_for_status()
transactions = response.json().get("results", [])

print(f"Transaction records retrieved: {len(transactions)}")

# with pagnition (after the mini pipeline is done)
# transactions = []

# with requests.Session() as session:
#     while True:
#         response = session.post(TRANSACTION_ENDPOINT, json=transaction_payload, timeout=60)
#         response.raise_for_status()
#         data = response.json()
#         page_results = data.get("results", [])
#         transactions.extend(page_results)

#         print(
#             f"Page {transaction_payload['page']}: "
#             f"{len(page_results)} records retrieved"
#             )
        
#         page_metadata = data.get("page_metadata", {})

#         if not page_metadata.get("hasNext", False):
#             break

#         transaction_payload["page"] = page_metadata["next"]

# print(f"\nTotal transaction records: {len(transactions)}")


# --------------------------------------------------
# 3. SAVE RAW TRANSACTION DATA
# --------------------------------------------------

with open(
    output_dir / "transactions_raw.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        transactions,
        file,
        indent=2,
        ensure_ascii=False
    )

transactions_df = pd.DataFrame(transactions)

# # --------------------------------------------------
# # 5. IDENTIFY CANDIDATE MODIFICATIONS (maybe can be done in sql?)
# # --------------------------------------------------

# candidates = transactions_df[
#     (transactions_df["Mod"].astype(str) != "0") &
#     (transactions_df["Action Type"].isin(["A", "B", "D"]))
# ].copy()

# print(f"Candidate modifications identified: {len(candidates)}")


# --------------------------------------------------
# 4. SAVE TRANSACTION DATA AS CSV
# --------------------------------------------------

transactions_df.to_csv(
    output_dir / "transactions_raw.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nData extraction completed successfully.")
print(f"Raw JSON: {output_dir / 'transactions_raw.json'}")
print(f"Raw CSV: {output_dir / 'transactions_raw.csv'}")
# print(f"Candidates CSV: {output_dir / 'candidate_modifications.csv'}")


