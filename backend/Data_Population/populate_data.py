from datetime import datetime
import pandas as pd
from azure.cosmos import CosmosClient, PartitionKey
import uuid
import os
from dotenv import load_dotenv
load_dotenv()

# ----------------------------
# 1️⃣ Configuration
# ----------------------------
COSMOS_CONNECTION_STRING = os.getenv("COSMOS_CONN_STRING")
DATABASE_NAME = "optiSkillDB"
CONTAINER_NAME = "optiSkillContainer"
PARTITION_KEY = "/id"  # adjust if you have another partition key

EXCEL_FILE = "Book1 (1).xlsx"  # path to your Excel file
SHEET_NAME = "Sheet1"     # specify if not the first sheet

client = CosmosClient.from_connection_string(COSMOS_CONNECTION_STRING)
database = client.create_database_if_not_exists(DATABASE_NAME)
container = database.create_container_if_not_exists(
    id=CONTAINER_NAME,
    partition_key=PartitionKey(path=PARTITION_KEY),
    offer_throughput=400
)

# ----------------------------
# Read Excel
# ----------------------------
df = pd.read_excel(EXCEL_FILE, sheet_name=SHEET_NAME)
print(f"📄 Loaded {len(df)} rows from Excel")

# ----------------------------
# Helper to make row JSON safe
# ----------------------------
def make_json_serializable(obj):
    """Convert Timestamps, datetimes, and NaN to JSON serializable values."""
    if isinstance(obj, (pd.Timestamp, datetime)):
        return obj.isoformat()  # '2025-10-29T12:45:00'
    if pd.isna(obj):
        return None
    return obj

# ----------------------------
# Insert into Cosmos DB
# ----------------------------
for _, row in df.iterrows():
    doc = {k: make_json_serializable(v) for k, v in row.items()}

    if "id" not in doc or pd.isna(doc["id"]):
        doc["id"] = str(uuid.uuid4())

    try:
        container.upsert_item(doc)
        print(f"✅ Inserted: {doc['id']}")
    except Exception as e:
        print(f"⚠️ Failed to insert row: {e}")

print("🎉 Data upload completed!")